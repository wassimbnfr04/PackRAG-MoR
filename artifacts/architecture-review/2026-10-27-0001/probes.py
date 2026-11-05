"""Architecture counterexamples. Synthetic fixtures; zero native model calls.

Run from the repository with the existing Python environment. Writes only beside
this script and refuses to replace results. The test encoder/tokenizer and the
deliberately unrelated emission are doubles, not measurements of model quality.
"""
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
OUT = Path(__file__).resolve().parent
assert not (OUT / 'results.json').exists(), 'Use a fresh versioned directory'
(OUT / 'temporary').mkdir(exist_ok=False)
tempfile.tempdir = str(OUT / 'temporary')

from nacl.signing import SigningKey
from kpack_builder.core import key_id, write_archive
from product.packrag.generation_policy import QUOTES
from product.packrag.generator_api import Generated
from product.packrag.packs import SessionRegistry, VerifiedPack
from product.packrag.relevance import RelevanceSignal, mark_relevance
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL, validate_compatibility
from product.packrag.runtime import PackRAG
from product.packrag.selection import SelectionItem, SelectionFailure, select
from product.tests.test_runtime_contracts import UnitEncoder, UnitTokenizer
from scripts.m5_synthetic_pack import build_pack

results = []
def record(name, **values):
    results.append(dict(name=name, **values))

weak = RelevanceSignal(False, 1, 2, .40, True, .80, .90)
strong = RelevanceSignal(False, 2, 1, .95, True, .80, .90)
paired = mark_relevance([weak, strong])
alone = mark_relevance([strong])
assert paired == (False, False) and alone == (True,)
record('first_nonexact_gate_hides_qualifying_lower_candidate',
       weak_first_and_strong_second=list(paired), strong_alone=list(alone),
       evidence_kind='actual relevance function with synthetic scores')

class AuditGenerator(UnitTokenizer):
    metadata = {'audit': 'synthetic-generator-no-inference'}
    generation_policy = QUOTES
    def __init__(self):
        self.calls = 0
    def generate(self, prompt):
        self.calls += 1
        # Deliberately choose an unrelated but verbatim allowed line. This tests
        # the delivery contract; it is not an actual LFM model prediction.
        index = next((i for i, row in enumerate(prompt.evidence, 1)
                      if 'Garden' in row.chunk['canonical_text']), 1)
        text = prompt.representations[index - 1].text.strip()
        return Generated('</think>1. ' + text + f' [S{index}]', False, (),
                         {'synthetic': True, 'native_model_calls': 0})

query = Query('How do I inspect Cobalt-Q?', '2026-10-27')
empty_generator = AuditGenerator()
empty = PackRAG(SessionRegistry(), UnitEncoder(), empty_generator, QUOTES).answer(query)
assert empty['state'] == 'NO_ACTIVE_PACK' and empty_generator.calls == 0
record('no_pack_general_question_is_blocked', state=empty['state'],
       synthetic_generator_calls=empty_generator.calls)

path, public, _ = build_pack(OUT / 'english-fixture', [
    dict(id='pump', title='Cobalt-Q', text='Disconnect Cobalt-Q power before inspection.', aliases=['Cobalt-Q']),
    dict(id='garden', title='Garden', text='Garden seedlings need moist soil.', aliases=[]),
], UnitEncoder(), schema='1.0', name='audit-english')

ar_path, ar_public, _ = build_pack(OUT / 'arabic-fixture', [
    dict(id='garden-ar', title='حديقة', text='تحتاج الشتلات إلى تربة رطبة.', aliases=[]),
], UnitEncoder(), language='ar', schema='1.1', name='audit-arabic')
with zipfile.ZipFile(ar_path) as z:
    manifest = json.loads(z.read('manifest.json'))
    payloads = {entry['path']: z.read(entry['path']) for entry in manifest['files']}
manifest['schema_version'] = '1.0'
manifest['generator_compatibility'].update(core_api='1.x', preferred_generator_language='en')
signer = SigningKey.generate()
manifest['publisher']['key_id'] = key_id(bytes(signer.verify_key))
legacy_ar = OUT / 'arabic-without-english-rendering.kpack'
write_archive(legacy_ar, manifest, payloads, signer)
(OUT / 'arabic-legacy-public-key.raw').write_bytes(bytes(signer.verify_key))

with VerifiedPack(path, [public], developer_mode=True) as english:
    registry = SessionRegistry(); registry.activate(english)
    generator = AuditGenerator()
    result = PackRAG(registry, UnitEncoder(), generator, QUOTES).answer(query)
    selected = [dict(chunk_id=r['chunk_id'], relevant=r['relevant']) for r in result['selected']]
    assert result['state'] == 'ANSWER_ACCEPTED'
    assert any(not r['relevant'] for r in selected)
    assert 'Garden seedlings' in result['answer']
    record('legacy_pool_admits_unrelated_literal_answer', state=result['state'],
           question=query.raw, deliberately_supplied_test_double_answer=result['answer'],
           selected=selected, synthetic_generator_calls=generator.calls,
           evidence_kind='signed fixture, real retrieval/selection/output contract, synthetic encoder/tokenizer/generator')
    with VerifiedPack(legacy_ar, [bytes(signer.verify_key)], developer_mode=True) as arabic:
        registry.activate(arabic)
        blocked_generator = AuditGenerator()
        blocked = PackRAG(registry, UnitEncoder(), blocked_generator, QUOTES).answer(query)
        assert blocked['state'] == 'NO_ELIGIBLE_GENERATOR_REPRESENTATION'
        assert blocked_generator.calls == 0
        record('unrelated_valid_pack_without_translation_blocks_request',
               state=blocked['state'], synthetic_generator_calls=blocked_generator.calls,
               candidates=[dict(pack_id=c['pack_id'], relevant=c['relevant']) for c in blocked['candidates']],
               evidence_kind='two signature-verified schema1.0 synthetic packs; no malformed pack required')
    try:
        validate_compatibility((english,), AR_RETRIEVAL)
    except ValueError as error:
        assert str(error) == 'UNSUPPORTED_RETRIEVAL_COMPATIBILITY'
        record('arabic_research_policy_rejects_active_legacy_pack', state=str(error),
               evidence_kind='actual compatibility function with a verified legacy fixture')
    else:
        raise AssertionError('Expected compatibility rejection')

items = (
    SelectionItem('useful', 1, ('s1', 'h1'), 's1', (1, .9, 0, .9), ()),
    SelectionItem('later-conflict', 2, ('s2', 'h2'), 's2', (1, .1, 0, .1), (), resolved=False),
)
try:
    select(items, chunk_cap=1, evidence_cap=100, prefill_cap=200, measure=lambda keys:(10, 20))
except SelectionFailure as error:
    assert str(error) == 'LEGAL_CONFLICT_UNRESOLVED'
    record('later_pool_conflict_rejects_already_filled_selection', state=str(error),
           evidence_kind='selection unit probe; applicability is not represented in this interface')
else:
    raise AssertionError('Expected conflict rejection')

source_paths = [
    'product/packrag/runtime.py', 'product/packrag/retrieval.py', 'product/packrag/relevance.py',
    'product/packrag/prompt.py', 'product/packrag/selection.py', 'product/packrag/representations.py',
    'product/packrag/retrieval_m5b.py', 'product/packrag/output.py', 'product/packrag/generation_policy.py',
    'product/tests/test_runtime_contracts.py', 'scripts/m5_synthetic_pack.py',
]
payload = dict(schema='architecture-counterexamples-v1', date='2026-10-27',
               native_model_calls=0, phone_calls=0, production_files_modified=False,
               note='Synthetic counterexamples demonstrate software behavior, not failure rates or real model outputs.',
               checks=results,
               source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in source_paths})
(OUT / 'results.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(dict(checks=len(results), native_model_calls=0, results=results), ensure_ascii=False, indent=2))
