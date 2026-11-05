"""Versioned scope contracts and actual-format integration; no LFM quality claim."""
import json
import zipfile
from pathlib import Path
from contextlib import ExitStack
import pytest
from nacl.signing import SigningKey
from kpack_builder.core import key_id, write_archive
from product.packrag.admission import AdmissionProfile, focused_keys
from product.packrag.relevance import RelevanceSignal, mark_relevance_v2
from product.packrag.config import RuntimeContractError
from product.packrag.generation_policy import QUOTES
from product.packrag.generator_api import Generated
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.runtime import PackRAG
from product.packrag.retrieval import Query
from product.tests.test_runtime_contracts import UnitEncoder, UnitTokenizer
from scripts.m5_synthetic_pack import build_pack
from product.tests.test_conflict_integration import packs as conflict_packs, REFERENCE as CONFLICT_REFERENCE, ControlledGenerator
from types import SimpleNamespace
import numpy as np

CONTRACT=json.loads((Path(__file__).parent/'fixtures/admission-v2-contracts.json').read_text(encoding='utf8'))


@pytest.mark.parametrize('case',CONTRACT['gates'],ids=lambda c:c['id'])
def test_fixed_candidate_wise_gate(case):
    assert list(mark_relevance_v2([RelevanceSignal(*row) for row in case['signals']]))==case['expected']


@pytest.mark.parametrize('case',CONTRACT['scopes'],ids=lambda c:c['id'])
def test_fixed_companion_closure(case):
    rows=[(key,tuple(pair),relevant,tuple(map(tuple,required))) for key,pair,relevant,required in case['items']]
    if 'error' in case:
        with pytest.raises(RuntimeContractError,match=case['error']):focused_keys(rows)
    else:assert list(focused_keys(rows))==case['expected']


class Emission(UnitTokenizer):
    metadata={'synthetic_generator':True}
    generation_policy=QUOTES
    def __init__(self):self.calls=0
    def generate(self,prompt):
        self.calls+=1
        # Deliberately choose irrelevant text if the pipeline permits it.
        index=next((i for i,c in enumerate(prompt.evidence) if 'Garden' in c.chunk['canonical_text']),0)
        return Generated('</think>1. '+prompt.representations[index].text.strip()+f' [S{index+1}]',False,(),{})


@pytest.fixture
def pack_inputs(tmp_path):
    english,public,_=build_pack(tmp_path/'en',[
        dict(id='pump',title='Cobalt-Q',text='Disconnect Cobalt-Q power before inspection.',aliases=['Cobalt-Q']),
        dict(id='garden',title='Garden',text='Garden seedlings need moist soil.',aliases=[]),
    ],UnitEncoder(),schema='1.0',name='admission-english')
    ar,_,_=build_pack(tmp_path/'ar',[dict(id='garden-ar',title='حديقة',text='تحتاج الشتلات إلى تربة رطبة.',aliases=[])],
        UnitEncoder(),language='ar',schema='1.1',name='admission-arabic')
    with zipfile.ZipFile(ar) as z:
        manifest=json.loads(z.read('manifest.json'));payload={f['path']:z.read(f['path']) for f in manifest['files']}
    signer=SigningKey.generate();manifest['schema_version']='1.0'
    manifest['generator_compatibility'].update(core_api='1.x',preferred_generator_language='en')
    manifest['publisher']['key_id']=key_id(bytes(signer.verify_key))
    ar=tmp_path/'arabic-without-translation.kpack';write_archive(ar,manifest,payload,signer)
    return [(english,public),(ar,bytes(signer.verify_key))]


@pytest.mark.parametrize('include_arabic',[False,True])
def test_irrelevant_text_and_unrelated_pack_cannot_poison_prompt(pack_inputs,include_arabic):
    with ExitStack() as stack:
        registry=SessionRegistry()
        for path,key in pack_inputs[:2 if include_arabic else 1]:
            registry.activate(stack.enter_context(VerifiedPack(path,[key],developer_mode=True)))
        query=Query('How do I inspect Cobalt-Q?','2026-10-27')
        legacy=PackRAG(registry,UnitEncoder(),Emission(),QUOTES).answer(query)
        generator=Emission()
        improved=PackRAG(registry,UnitEncoder(),generator,QUOTES,admission_profile=AdmissionProfile.FOCUSED).answer(query)
        assert legacy['state']==('NO_ELIGIBLE_GENERATOR_REPRESENTATION' if include_arabic else 'ANSWER_ACCEPTED')
        if not include_arabic:
            assert 'Garden' in legacy['answer']
            assert not legacy['admission_scope']['required_companions']
            assert legacy['admission_scope']['legacy_unadmitted']
        assert improved['state']=='ANSWER_ACCEPTED' and generator.calls==1
        assert len(improved['selected'])==1 and 'Disconnect Cobalt-Q' in improved['answer']
        assert 'Garden' not in improved['answer']
        assert len(improved['admission_scope']['excluded'])>=1


def test_profile_change_during_query_does_not_reach_generator(pack_inputs):
    path,key=pack_inputs[0]
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack);generator=Emission()
        class MutatingEncoder(UnitEncoder):
            def encode(self,text):
                runtime.admission_profile=AdmissionProfile.LEGACY
                return super().encode(text)
        runtime=PackRAG(registry,MutatingEncoder(),generator,QUOTES,admission_profile=AdmissionProfile.FOCUSED)
        result=runtime.answer(Query('Cobalt-Q','2026-10-27'))
        assert result['state']=='RUNTIME_PROFILE_CHANGED' and generator.calls==0


def test_uncalibrated_natural_question_still_requires_measurement(pack_inputs):
    path,key=pack_inputs[0]
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack);generator=Emission()
        result=PackRAG(registry,UnitEncoder(),generator,QUOTES,admission_profile=AdmissionProfile.FOCUSED).answer(
            Query('What is the safest first inspection step?','2026-10-27'))
        assert result['state']=='NO_RELEVANT_EVIDENCE' and generator.calls==0


@pytest.mark.parametrize('case_id',['UNKNOWN','FIVE_COMPANIONS','AUTHORITY','AMENDS','EXCEPTION'])
def test_focused_scope_preserves_admitted_conflict_contracts(conflict_packs,case_id):
    case=next(c for c in CONFLICT_REFERENCE['cases'] if c['id']==case_id)
    registry=SessionRegistry()
    for name in case['packs']:registry.activate(conflict_packs[name])
    encoder=SimpleNamespace(encode=lambda _:np.asarray(case['query_vector'],dtype=np.float32))
    query=Query(case['raw'],case['as_of'],case['jurisdiction'])
    before=PackRAG(registry,encoder,ControlledGenerator()).answer(query)
    generator=ControlledGenerator()
    after=PackRAG(registry,encoder,generator,admission_profile=AdmissionProfile.FOCUSED).answer(query)
    assert after['state']==before['state']
    if after['state']=='ANSWER_ACCEPTED':
        assert {c['chunk_id'] for c in after['selected']}=={c['chunk_id'] for c in before['selected']}
    else:assert generator.calls==0
