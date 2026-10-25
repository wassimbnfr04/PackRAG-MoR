"""Separate versioned host output contracts; old profiles remain available."""
from dataclasses import dataclass
from itertools import permutations
import json
import re
import unicodedata
from .config import ROOT,verify_file,RuntimeContractError
from .grounded_policy import GroundedPolicy
from .grounded_validation import GroundedOutput,script_language,identifiers
from .quantity_provenance import validate_quantities,facts

# The exact file digest is deliberately pinned independently of v1.
CONFIG_SHA='ef5d68c353624bfc510961ff80df1e87e44e701671e4c5bfbdf0daec4fb5f38b'
verify_file(ROOT/'config/generation-profile-grounded-answer-v2.json',CONFIG_SHA)
CONFIG=json.loads((ROOT/'config/generation-profile-grounded-answer-v2.json').read_text(encoding='utf8'))
QUOTE_CONFIG_SHA='6025164a15398885ba49903e77bff4cbfe6af8ac555979bceca0cb9bab826718'
verify_file(ROOT/'config/generation-profile-quotes-research-v2.json',QUOTE_CONFIG_SHA)
QUOTE_CONFIG=json.loads((ROOT/'config/generation-profile-quotes-research-v2.json').read_text(encoding='utf8'))


@dataclass(frozen=True)
class GroundedV2Policy(GroundedPolicy):
    quotes_only: bool=False
    def runtime_profile(self,baseline):
        return dict(baseline,profile_id=self.profile_id,context_tokens=self.context,generated_tokens_cap=self.generated,
                    compatible_retrieval_profile='m5b-ar-v1',generation_profile_sha256=QUOTE_CONFIG_SHA if self.quotes_only else CONFIG_SHA,
                    decoding_contract='quote-unit-references-v2' if self.quotes_only else CONFIG['decoding_contract_id'],reasoning_budget_tokens=self.reasoning_budget_tokens)


GROUNDED_V2=GroundedV2Policy('grounded-answer-v2',3072,1536,CONFIG['system_suffix'])
QUOTES_V2=GroundedV2Policy('quotes-research-v2',3072,1536,QUOTE_CONFIG['system_suffix'],quotes_only=True)


def is_v2(policy):return policy in (GROUNDED_V2,QUOTES_V2)


def grammar(units,policy=GROUNDED_V2):
    sources=tuple(dict.fromkeys(u.source for u in units));literal=lambda x:json.dumps(x,ensure_ascii=False)
    if not units or len(units)>64 or len(sources)>4:raise RuntimeContractError('INPUT_TOO_LONG')
    choice='"QUOTES:\\n" refs' if policy.quotes_only else '"ANSWER:\\n" claims ("\\nGAP: " gap)? "\\nQUOTES:\\n" refs'
    return '\n'.join([
        'root ::= "</think>" pad ("INSUFFICIENT_EVIDENCE" | '+choice+') pad',
        'claims ::= claim ("\\n" claim){0,7}',
        r'claim ::= ([^\x00-\x1f\[\]<>:.!?؟。] | [0-9] "." [0-9]){1,600} [.!?؟。]? " " cites',
        'cites ::= '+' | '.join(literal(''.join('['+s+']' for s in v)) for n in range(1,len(sources)+1) for v in permutations(sources,n)),
        r'gap ::= [^\x00-\x1f\[\]<>:]{3,300}',
        'refs ::= ref ("\\n" ref){0,3}',
        'ref ::= '+' | '.join(literal(u.reference) for u in units),
        r'pad ::= ("\n" | "\n\n")?',
    ])+'\n'


@dataclass(frozen=True)
class V2Output(GroundedOutput):
    gap: str | None=None
    normalizations: tuple=()
    quantity_provenance: tuple=()


def validate(buffer,units,question,*,truncated=False,policy=GROUNDED_V2):
    reject=lambda reason:V2Output('OUTPUT_REJECTED',reason=reason)
    if truncated or buffer.count('</think>')!=1:return V2Output('GENERATION_UNUSABLE',reason='unfinished_reasoning_or_truncated')
    final=buffer.split('</think>',1)[1].strip()
    if not final or '<' in final or '>' in final or any(unicodedata.category(c)=='Cf' for c in final):return reject('empty_or_control_in_final')
    if final=='INSUFFICIENT_EVIDENCE':return V2Output('INSUFFICIENT_EVIDENCE')
    by_ref={u.reference:u for u in units};supplied={u.source for u in units}
    if any(s not in supplied for s in re.findall(r'\[(S\d+)\]',final)):return reject('unknown_citation')
    if policy.quotes_only:
        if not final.startswith('QUOTES:\n'):return reject('invalid_sections')
        answer='';quote_text=final[len('QUOTES:\n'):]
    else:
        if not final.startswith('ANSWER:\n') or final.count('\nQUOTES:\n')!=1:return reject('invalid_sections')
        answer,quote_text=final[len('ANSWER:\n'):].split('\nQUOTES:\n')
    raw_refs=quote_text.splitlines();refs=tuple(dict.fromkeys(raw_refs))
    if not 1<=len(raw_refs)<=4 or any(r not in by_ref for r in refs):return reject('invalid_quote_reference')
    notes=['DUPLICATE_QUOTE_REFERENCE_DEDUPLICATED'] if len(refs)!=len(raw_refs) else []
    quotes=tuple(by_ref[r] for r in refs);quote_sources=tuple(dict.fromkeys(u.source for u in quotes))
    def fallback(reason):
        return V2Output('QUOTES_ONLY',citations=quote_sources,reason=reason,quotes=quotes,normalizations=tuple(notes))
    if policy.quotes_only:return fallback('research_quotes_selected')
    gap=None
    if '\nGAP: ' in answer:
        if answer.count('\nGAP: ')!=1:return reject('invalid_gap')
        answer,gap=answer.split('\nGAP: ')
        if not 3<=len(gap)<=300 or '\n' in gap or '[' in gap or ']' in gap:return reject('invalid_gap')
        if script_language(gap)!=script_language(question):return fallback('gap_language_mismatch')
        if not re.search(r'(?:غير متاح|غير مذكور|لا تتوفر|لم تتوفر|لا توفر|لا تقدم|لم يرد|لم ترد|لا يرد|لا توجد|لا يوجد|لا تتضمن|not provided|not available|not covered|unsupported|does not provide|do not provide)',gap,re.I):return reject('gap_not_explicitly_unsupported')
    lines=answer.splitlines()
    if not 1<=len(lines)<=8 or any(not line or len(line)>700 for line in lines):return fallback('answer_line_cap')
    normalized=[];citations=[];ledger=[];assignments={}
    for line in lines:
        tail=re.search(r'((?:\[S[1-9][0-9]*\]){1,8})$',line)
        if not tail or tail.start()<2 or not line[tail.start()-1].isspace():return fallback('uncited_sentence')
        prose=line[:tail.start()].strip()
        if re.search(r'[.!?؟。]\s+[^\W\d_]',prose):return fallback('multiple_sentences_on_line')
        if re.search(r'(?:\b(?:ANSWER|QUOTE_UNITS|QUOTES|SOURCE|GAP)\s*:|\bU[1-9][0-9]*\b|\b(?:pack_id|manifest_sha256|canonical_text)\s*[=:])',prose):return fallback('protocol_contamination')
        if '[' in prose or ']' in prose:return fallback('citation_not_at_sentence_end')
        ids=tuple(dict.fromkeys(re.findall(r'\[(S\d+)\]',tail[0])))
        if len(ids)!=len(re.findall(r'\[(S\d+)\]',tail[0])):notes.append('DUPLICATE_CITATION_ID_DEDUPLICATED')
        if not set(ids)<=set(quote_sources):return fallback('missing_supporting_quote')
        source='\n'.join(u.text for u in quotes if u.source in ids)
        reason,provenance=validate_quantities(prose,source,question)
        if reason:return fallback(reason)
        if not identifiers(prose)<=identifiers(source):return fallback('identifier_not_in_cited_units')
        # Explicit contradiction patterns only; no semantic completeness claim.
        reduced=re.sub(r'غير\s+محدود(?:ة)?|unlimited','',prose,flags=re.I)
        if re.search(r'غير\s+محدود(?:ة)?|unlimited',prose,re.I) and re.search(r'مقيد|حد اقصي|حد أقصى|limited|capped',reduced,re.I):return fallback('explicit_internal_contradiction')
        for q in facts(prose):
            subject=re.sub(r'\s+',' ',prose[max(0,q.start-45):q.start]).strip()
            if q.unit and len(subject.split())>=2:
                key=(ids,q.unit,subject)
                if key in assignments and assignments[key]!=q.value:return fallback('repeated_subject_quantity_conflict')
                assignments[key]=q.value
        ledger.extend(provenance);citations.extend(ids)
        normalized.append(prose+' '+''.join('['+s+']' for s in ids))
    if script_language('\n'.join(normalized))!=script_language(question):return fallback('answer_language_mismatch')
    return V2Output('ANSWER_PARTIAL' if gap else 'ANSWER_ACCEPTED','\n'.join(normalized),tuple(dict.fromkeys(citations+list(quote_sources))),
        None,quotes,True,('structure_valid','quantity_provenance_checked','semantic_faithfulness_not_verified'),gap,tuple(dict.fromkeys(notes)),tuple(ledger))
