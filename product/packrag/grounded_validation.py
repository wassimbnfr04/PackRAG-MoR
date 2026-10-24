"""Independent structural checks, NOT a semantic entailment/accuracy oracle."""
from dataclasses import dataclass
import re
import unicodedata
from .grounded_policy import QuoteUnit

_CITE = re.compile(r'\[S[1-9][0-9]*\]')
_TAIL = re.compile(r'((?:\[S[1-9][0-9]*\]){1,4})$')


@dataclass(frozen=True)
class GroundedOutput:
    state: str
    text: str | None = None
    citations: tuple[str, ...] = ()
    reason: str | None = None
    quotes: tuple[QuoteUnit, ...] = ()
    explanation_available: bool = False
    checks: tuple[str, ...] = ()


def script_language(text):
    letters = [c for c in text if unicodedata.category(c).startswith('L')]
    if not letters:
        return 'und'
    ar = sum('ARABIC' in unicodedata.name(c, '') for c in letters)
    latin = sum('LATIN' in unicodedata.name(c, '') for c in letters)
    return 'ar' if ar / len(letters) >= .6 else 'en' if latin / len(letters) >= .6 else 'und'


def numeric_form(text):
    text = unicodedata.normalize('NFKC', text).replace('\u066b', '.').replace('\u066c', ',').replace('\u066a', '%').replace('\u2212', '-')
    return ''.join(str(unicodedata.decimal(c)) if unicodedata.category(c) == 'Nd' else c for c in text)


def numeric_tokens(text):
    # Exact contiguous numeric forms; never allow 5 because 15 is present. ASCII
    # model/law IDs containing digits are additionally matched as whole tokens.
    text = numeric_form(text)
    values = set()
    for match in re.finditer(r'[+-]?[0-9]+(?:[.,:/-][0-9]+)*(?:\s*%)?', text):
        value = re.sub(r'\s+', '', match[0])
        left, right = text[:match.start()].rstrip(), text[match.end():].lstrip()
        # Unicode currency symbols are domain-independent numeric markers;
        # do not equate $12, €12, 12%, -12 and a bare 12.
        if left and unicodedata.category(left[-1]) == 'Sc':
            before_currency = left[:-1].rstrip()
            if before_currency and before_currency[-1] in '+-' and value[0] not in '+-':
                value = before_currency[-1] + value
            value = left[-1] + value
        if (right and unicodedata.category(right[0]) == 'Sc' and
                not re.match(r'\s*[+-]?[0-9]', right[1:])):
            value = right[0] + value
        values.add(value)
    return frozenset(values)


def identifiers(text):
    words = re.findall(r'(?<![\w-])[A-Za-z0-9]+(?:[-_/][A-Za-z0-9]+)*(?![\w-])', numeric_form(text))
    return frozenset(w.casefold() for w in words if any(c.isalpha() for c in w) and any(c.isdigit() for c in w))


def validate_grounded(buffer, units, question, *, truncated=False):
    units = tuple(units)
    by_ref = {u.reference: u for u in units}
    supplied = {u.source for u in units}
    def reject(reason, state='OUTPUT_REJECTED'):
        return GroundedOutput(state, reason=reason)
    if truncated or buffer.count('</think>') != 1:
        return reject('unfinished_reasoning_or_truncated', 'GENERATION_UNUSABLE')
    final = buffer.split('</think>', 1)[1].strip()
    if not final or '<' in final or '>' in final or any(unicodedata.category(c) == 'Cf' for c in final):
        return reject('empty_or_control_in_final', 'GENERATION_UNUSABLE')
    if final == 'INSUFFICIENT_EVIDENCE':
        return GroundedOutput('INSUFFICIENT_EVIDENCE')
    # Never salvage unknown references, even when another quote is legitimate.
    if any(c[1:-1] not in supplied for c in _CITE.findall(final)):
        return reject('unknown_citation')
    if '[' in _CITE.sub('', final) or ']' in _CITE.sub('', final):
        return reject('malformed_citation')
    if not final.startswith('ANSWER:\n') or final.count('\nQUOTES:\n') != 1:
        return reject('invalid_sections')
    answer, quote_text = final[len('ANSWER:\n'):].split('\nQUOTES:\n')
    refs = quote_text.splitlines()
    if not 1 <= len(refs) <= 4 or len(set(refs)) != len(refs) or any(r not in by_ref for r in refs):
        return reject('invalid_quote_reference')
    quotes = tuple(by_ref[r] for r in refs)
    quote_sources = tuple(dict.fromkeys(u.source for u in quotes))
    def fallback(reason):
        return GroundedOutput('QUOTES_ONLY', None, quote_sources, reason, quotes, False,
                              ('quote_reference_valid',))
    lines = answer.splitlines()
    if not 1 <= len(lines) <= 8 or any(not line or len(line) > 700 for line in lines):
        return fallback('answer_line_cap')
    question_language = script_language(question)
    if question_language == 'und':
        return fallback('question_language_undetermined')
    citations = []
    for line in lines:
        tail = _TAIL.search(line)
        if not tail or tail.start() < 2 or not line[tail.start() - 1].isspace():
            return fallback('uncited_sentence')
        prose = line[:tail.start()].strip()
        if '[' in prose or ']' in prose:
            return fallback('citation_not_at_sentence_end')
        # One sentence per line; conservative punctuation rule is documented.
        if re.search(r'[.!?؟。]\s+[^\W\d_]', prose):
            return fallback('multiple_sentences_on_line')
        ids = tuple(c[1:-1] for c in _CITE.findall(tail[0]))
        if len(ids) != len(set(ids)) or not set(ids) <= set(quote_sources):
            return fallback('missing_supporting_quote')
        cited_text = '\n'.join(u.text for u in quotes if u.source in ids)
        if not numeric_tokens(prose) <= numeric_tokens(cited_text):
            return fallback('numeric_not_in_cited_units')
        if not identifiers(prose) <= identifiers(cited_text):
            return fallback('identifier_not_in_cited_units')
        citations.extend(ids)
    prose = '\n'.join(_TAIL.sub('', line) for line in lines)
    if script_language(prose) != question_language:
        return fallback('answer_language_mismatch')
    return GroundedOutput('ANSWER_ACCEPTED', answer, tuple(dict.fromkeys(tuple(citations) + quote_sources)),
        None, quotes, True, ('structure_valid', 'citation_ids_valid',
                            'quote_reference_valid', 'numeric_identifier_tokens_present', 'script_compatible'))
