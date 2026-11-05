"""Contracts/integration only; synthetic emissions are not real-model quality."""
from dataclasses import replace
import tempfile
import numpy as np
import pytest

from product.packrag.admission import AdmissionProfile
from product.packrag.coverage_context import request_spans, coverage_context
from product.packrag.config import RuntimeContractError
from product.packrag.generator_api import Generated
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.plain_policy import PLAIN_FR_V2
from product.packrag.prompt import prepare
from product.packrag.retrieval import Query, retrieve
from product.packrag.runtime import PackRAG
from product.tests.test_runtime_contracts import UnitTokenizer
from scripts.m5_synthetic_pack import build_pack


class Encoder:
    def __init__(self): self.calls=[]
    def encode(self,text):
        self.calls.append(text)
        vector=np.zeros(384,dtype=np.float32)
        vector[0 if 'fan' in text.lower() or 'maternity' in text.lower() else 1]=1
        return vector


@pytest.fixture
def fixture(tmp_path,monkeypatch):
    monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
    rows=[dict(id='fan',title='fan procedure',text='Disconnect power before fan inspection.'),
          dict(id='tube',title='tube procedure',text='Deflate the tube before removal.'),
          dict(id='condition',title='Required condition',text='Stop the inspection when the socket is damaged.')]
    path,key,ids=build_pack(tmp_path/'pack',rows,Encoder(),language='en',name='coverage-contract')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        yield pack,ids


@pytest.mark.parametrize('text,count',[
    ('How should I clean the fan and reconnect its connector?',1),
    ('What tools and handling precautions are specified for this procedure?',1),
    ('What is the maternity leave duration and which breaks are provided after returning to work?',2),
    ('How should I clean the fan? How should I replace the tube?',2),
    ('Comparez les heures de travail, puis indiquez la durée du repos hebdomadaire.',2),
    ('Clean the cooling fan and explain the precautions and give the documented reassembly steps.',2),
])
def test_verbatim_bounded_request_spans(text,count):
    parts=request_spans(text)
    assert len(parts)==count
    assert all(text[p.start:p.end]==p.text for p in parts)


def test_compound_allocates_both_roots_without_an_extra_retrieval(fixture):
    pack,ids=fixture;encoder=Encoder()
    query=Query('How should I clean the fan and how should I replace the tube?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    selected,required,diagnostic=coverage_context(pool,query,encoder,vector,(pack,))
    assert len(encoder.calls)==3 and diagnostic['extra_encoder_calls']==2
    assert {c.chunk['chunk_id'] for c in selected}==set(ids[:2])
    assert len(required)==2 and all(len(v)==2 for v in required.values())
    assert diagnostic['fetched_by_identity']==[]
    assert diagnostic['semantic_coverage']=='NOT_VERIFIED'


def test_missing_retrieved_companion_is_fetched_with_no_fabricated_ranks(fixture):
    pack,ids=fixture;encoder=Encoder();query=Query('How should I inspect the fan safely?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    pack.relations=(dict(from_chunk_id=ids[0],to_chunk_id=ids[2],relation_type='requires',provenance='curated',confidence=1.),)
    root=next(c for c in pool if c.chunk['chunk_id']==ids[0])
    selected,required,diagnostic=coverage_context([root],query,encoder,vector,(pack,))
    fetched=next(c for c in selected if c.chunk['chunk_id']==ids[2])
    assert fetched.final_rank is None and fetched.sparse_rank is None and fetched.dense_rank is None
    assert fetched.rrf==0 and not fetched.relevant and fetched.origin_records
    assert diagnostic['fetched_by_identity']==[fetched.origin_key]
    assert len(required[root.origin_key])==2


def test_dependency_cycle_terminates(fixture):
    pack,ids=fixture;encoder=Encoder();query=Query('How should I inspect the fan safely?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    pack.relations=tuple(dict(from_chunk_id=a,to_chunk_id=b,relation_type='requires',provenance='curated',confidence=1.)
        for a,b in ((ids[0],ids[2]),(ids[2],ids[0])))
    root=next(c for c in pool if c.chunk['chunk_id']==ids[0])
    selected,_,_=coverage_context([root],query,encoder,vector,(pack,))
    assert len(selected)==2


def test_unknown_dependency_rejects(fixture):
    pack,ids=fixture;encoder=Encoder();query=Query('How should I inspect the fan safely?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    pack.relations=(dict(from_chunk_id=ids[0],to_chunk_id='missing',relation_type='requires',provenance='curated',confidence=1.),)
    with pytest.raises(RuntimeContractError,match='UNKNOWN_REQUIRED_EVIDENCE'):
        coverage_context(pool,query,encoder,vector,(pack,))


def test_failed_calibrated_admission_is_not_overridden(fixture):
    pack,_=fixture;encoder=Encoder();query=Query('How should I inspect the fan safely?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    pack.manifest['calibration']['status']='CALIBRATED'
    selected,required,_=coverage_context(pool,query,encoder,vector,(pack,))
    assert selected==[] and required=={}


def test_independent_parts_are_atomic_under_actual_selection_contract(fixture):
    pack,_=fixture;encoder=Encoder()
    query=Query('How should I clean the fan and how should I replace the tube?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    selected,required,diagnostic=coverage_context(pool,query,encoder,vector,(pack,))
    class TooLarge(UnitTokenizer):
        metadata={'synthetic':True}
        def render_tokens(self,system,user):
            count=user.count('<SOURCE ')
            return list(range(1100 if count>1 else 400))
    with pytest.raises(RuntimeContractError,match='INPUT_TOO_LONG'):
        prepare(query,(pack.identity,),selected,TooLarge(),PLAIN_FR_V2,required_by_origin=required,
            selection_order=diagnostic['selection_order'])


def test_local_selection_order_does_not_change_fused_retrieval_rank(fixture):
    pack,ids=fixture;encoder=Encoder();query=Query('How should I inspect the fan safely?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    pack.relations=(dict(from_chunk_id=ids[0],to_chunk_id=ids[2],relation_type='requires',provenance='curated',confidence=1.),)
    root=replace(next(c for c in pool if c.chunk['chunk_id']==ids[0]),final_rank=2)
    selected,required,diagnostic=coverage_context([root],query,encoder,vector,(pack,))
    class Tokenizer(UnitTokenizer): metadata={'synthetic':True}
    prompt=prepare(query,(pack.identity,),selected,Tokenizer(),PLAIN_FR_V2,required_by_origin=required,
        selection_order=diagnostic['selection_order'])
    assert {e.chunk['chunk_id'] for e in prompt.evidence}=={ids[0],ids[2]}
    assert [e.final_rank for e in prompt.evidence]==[2,None]


def test_integrated_path_one_synthetic_generation_and_explicit_opt_in(fixture):
    pack,_=fixture;encoder=Encoder();registry=SessionRegistry();registry.activate(pack)
    class Generator(UnitTokenizer):
        metadata={'synthetic':True}
        generation_policy=PLAIN_FR_V2
        def __init__(self): self.calls=0
        def generate(self,prompt):
            self.calls+=1
            assert len(prompt.evidence)==2
            return Generated('private</think>Débranchez avant inspection. [S1]\n\nDégonflez avant retrait. [S2]',False,(),{})
    generator=Generator()
    with pytest.raises(RuntimeContractError,match='EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED'):
        PackRAG(registry,encoder,generator,PLAIN_FR_V2,admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE)
    runtime=PackRAG(registry,encoder,generator,PLAIN_FR_V2,
        admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE,allow_development_context=True)
    result=runtime.answer(Query('How should I clean the fan and how should I replace the tube?','2026-10-29'))
    assert generator.calls==1 and result['state']=='ANSWER_ACCEPTED'
    assert len(result['selected'])==2


def test_two_call_protocol_cannot_enter_the_bounded_profile(fixture):
    from product.packrag.structured_policy import TWO
    pack,_=fixture;registry=SessionRegistry();registry.activate(pack)
    with pytest.raises(RuntimeContractError,match='COVERAGE_REQUIRES_SINGLE_CALL_POLICY'):
        PackRAG(registry,Encoder(),UnitTokenizer(),TWO,
            admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE,allow_development_context=True)
