"""Experimental host profile. Legacy policy values/configuration stay unchanged."""
from dataclasses import dataclass, replace
import json
from itertools import permutations
from .config import ROOT, RuntimeContractError, verify_file
from .generation_policy import GenerationPolicy

GROUNDED_CONFIG_SHA = 'c3cb5abad44e95c52f351fe32c6b8cf66a5f41d21089d29c7c86d2aeeba3895c'
_path = ROOT / 'config/generation-profile-grounded-answer-v1.json'
verify_file(_path, GROUNDED_CONFIG_SHA)
_data = json.loads(_path.read_text(encoding='utf8'))
assert tuple(_data[k] for k in ('schema_version', 'compatible_retrieval_profile',
    'context_tokens', 'generated_tokens_cap', 'prefill_tokens_cap',
    'max_evidence_tokens_cap', 'max_evidence_chunks', 'max_quote_units',
    'max_answer_sentences', 'max_quote_lines')) == (1, 'mobile-v1', 3072, 1536, 1536, 1200, 4, 64, 8, 4)


@dataclass(frozen=True)
class GroundedPolicy(GenerationPolicy):
    reasoning_budget_tokens: int | None = None

    def system(self, baseline):
        return baseline + '\n' + self.suffix

    def runtime_profile(self, baseline):
        return dict(baseline, profile_id=self.profile_id, context_tokens=self.context,
            generated_tokens_cap=self.generated, compatible_retrieval_profile='mobile-v1',
            generation_profile_sha256=GROUNDED_CONFIG_SHA,
            decoding_contract=_data['decoding_contract_id'], reasoning_budget_tokens=self.reasoning_budget_tokens)


GROUNDED = GroundedPolicy(_data['profile_id'], 3072, 1536, _data['system_suffix'])
GROUNDED_OFF = replace(GROUNDED, reasoning_budget_tokens=0)
GROUNDED_CAPPED = replace(GROUNDED, reasoning_budget_tokens=256)


def is_grounded(policy):
    if policy in (GROUNDED, GROUNDED_OFF, GROUNDED_CAPPED):
        return True
    if type(policy).__module__ == __name__.rsplit('.',1)[0]+'.plain_policy':
        from .plain_policy import is_plain
        return is_plain(policy)
    # Legacy profiles do not depend on new optional research configuration.
    if type(policy).__module__ == __name__.rsplit('.',1)[0]+'.structured_policy':
        from .structured_policy import is_structured
        return is_structured(policy)
    if type(policy).__module__ != __name__.rsplit('.',1)[0]+'.grounded_v2':
        return False
    from .grounded_v2 import is_v2
    return is_v2(policy)


def system_for_evidence(policy, baseline, evidence):
    system = policy.system(baseline)
    if is_grounded(policy) and any(item.pack.manifest['domain'] == 'law' for item in evidence):
        system += '\nThis application is a reference aid, not legal advice; do not present an explanation as professional legal advice.'
    return system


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
        r'claim ::= ([^\x00-\x1f\[\]<>:.!?؟。] | [0-9] "." [0-9]){1,600} [.!?؟。]? " " cites',
        'cites ::= ' + ' | '.join(literal(''.join('[' + s + ']' for s in values))
                                 for n in range(1,len(sources)+1) for values in permutations(sources,n)),
        'refs ::= ref ("\\n" ref){0,3}',
        'ref ::= ' + ' | '.join(literal(u.reference) for u in units),
        r'pad ::= ("\n" | "\n\n")?',
    ]) + '\n'
