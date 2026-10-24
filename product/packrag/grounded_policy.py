"""Experimental host profile. Legacy policy values/configuration stay unchanged."""
from dataclasses import dataclass
import json
from .config import ROOT, RuntimeContractError, verify_file
from .generation_policy import GenerationPolicy

GROUNDED_CONFIG_SHA = '3985d66d02378b12e4146c55117e42c498afc4b514f3db14d2993c373b68a458'
_path = ROOT / 'config/generation-profile-grounded-answer-v1.json'
verify_file(_path, GROUNDED_CONFIG_SHA)
_data = json.loads(_path.read_text(encoding='utf8'))
assert tuple(_data[k] for k in ('schema_version', 'compatible_retrieval_profile',
    'context_tokens', 'generated_tokens_cap', 'prefill_tokens_cap',
    'max_evidence_tokens_cap', 'max_evidence_chunks', 'max_quote_units',
    'max_answer_sentences', 'max_quote_lines')) == (1, 'mobile-v1', 3072, 1536, 1536, 1200, 4, 64, 8, 4)


@dataclass(frozen=True)
class GroundedPolicy(GenerationPolicy):
    def system(self, baseline):
        return baseline + '\n' + self.suffix

    def runtime_profile(self, baseline):
        return dict(baseline, profile_id=self.profile_id, context_tokens=self.context,
            generated_tokens_cap=self.generated, compatible_retrieval_profile='mobile-v1',
            generation_profile_sha256=GROUNDED_CONFIG_SHA,
            decoding_contract=_data['decoding_contract_id'])


GROUNDED = GroundedPolicy(_data['profile_id'], 3072, 1536, _data['system_suffix'])


@dataclass(frozen=True)
class QuoteUnit:
    id: str
    source: str
    text: str

    @property
    def reference(self):
        return f'{self.id} [{self.source}]'


def grounded_units(texts):
    texts = tuple(texts)
    if not 1 <= len(texts) <= 4:
        raise RuntimeContractError('INPUT_TOO_LONG')
    rows = tuple((f'S{i}', line.strip()) for i, text in enumerate(texts, 1)
                 for line in text.splitlines() if line.strip())
    if not 1 <= len(rows) <= 64:
        raise RuntimeContractError('INPUT_TOO_LONG')
    return tuple(QuoteUnit(f'U{i}', source, text) for i, (source, text) in enumerate(rows, 1))


def grounded_grammar(units):
    units = tuple(units)
    sources = tuple(dict.fromkeys(u.source for u in units))
    if not units or len(units) > 64 or len(sources) > 4:
        raise RuntimeContractError('INPUT_TOO_LONG')
    literal = lambda value: json.dumps(value, ensure_ascii=False)
    return '\n'.join([
        'root ::= "</think>" pad ("INSUFFICIENT_EVIDENCE" | "ANSWER:\\n" claims "\\nQUOTES:\\n" refs) pad',
        'claims ::= claim ("\\n" claim){0,7}',
        # Citation tokens occur only at line ends. Prose stays free, bounded by
        # line length, number of claims and actual generated-token ceiling.
        r'claim ::= [^\x00-\x1f\[\]<>:]{1,600} " " cite{1,4}',
        'cite ::= ' + ' | '.join(literal('[' + s + ']') for s in sources),
        'refs ::= ref ("\\n" ref){0,3}',
        'ref ::= ' + ' | '.join(literal(u.reference) for u in units),
        r'pad ::= ("\n" | "\n\n")?',
    ]) + '\n'
