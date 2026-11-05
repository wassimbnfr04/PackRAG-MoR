"""Bounded v2 contracts. Synthetic vectors do not establish source relevance."""
import pytest
from product.packrag.coverage_context import request_spans,request_spans_v2,explicit_multiple_groups,coverage_context
from product.packrag.normalization import normalize
from product.packrag.retrieval import Query,retrieve
from product.packrag.admission import AdmissionProfile
from product.packrag.runtime import PackRAG
from product.packrag.packs import SessionRegistry
from product.packrag.plain_policy import PLAIN_FR_V2
from product.packrag.config import RuntimeContractError
from product.packrag.generator_api import Generated
from product.tests.test_coverage_context import fixture,Encoder
from product.tests.test_runtime_contracts import UnitTokenizer


@pytest.mark.parametrize('text',[
    'How should I remove and replace a punctured tube in the cycle tyre?',
    'According to the guide, how should I clean and reconnect the fan connector?',
    'What tools and handling precautions are used in the documented procedure?',
])
def test_actions_and_shared_objects_stay_together(text):
    assert len(request_spans_v2(text))==1


def test_v1_split_remains_reproducible():
    text='How should I remove and replace a punctured tube in the cycle tyre?'
    assert len(request_spans(text))==2 and len(request_spans_v2(text))==1


@pytest.mark.parametrize('text,expected',[
    ('What tools apply to fan and tube? Keep the two sets separate.',True),
    ('For both the fan and the tube, list the precautions.',True),
    ('Pour ces deux sujets, indiquez le congé et les pauses.',True),
    ('Clean both sides of the tyre and inspect its bead.',False),
    ('What tools and precautions apply to a fan?',False),
])
def test_explicit_plurality_is_bounded_and_conservative(text,expected):
    assert explicit_multiple_groups(text) is expected


def test_scoped_part_inputs_retain_original_question_without_source_text(fixture):
    pack,_=fixture;encoder=Encoder()
    query=Query('How should I clean the fan and how should I replace the tube?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    _,_,diagnostic=coverage_context(pool,query,encoder,vector,(pack,),revision='v2')
    assert len(encoder.calls)==3 and diagnostic['extra_encoder_calls']==2
    for part in diagnostic['request_spans']:
        assert part['embedding_input']==normalize(query.raw+'\n'+part['text'])
        assert query.raw[part['start']:part['end']]==part['text']
    assert diagnostic['semantic_coverage']=='NOT_VERIFIED'


def test_explicit_fallback_selects_two_actual_groups_without_extra_embedding(fixture):
    pack,ids=fixture;encoder=Encoder()
    query=Query('What tools and precautions apply to the fan and tube? Keep the two sets separate.','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    selected,_,diagnostic=coverage_context(pool,query,encoder,vector,(pack,),revision='v2')
    assert len(encoder.calls)==1 and diagnostic['allocation_mode']=='explicit-two-group-fallback'
    assert diagnostic['roots']==[c.origin_key for c in pool[:2]]
    assert len(selected)==2 and diagnostic['fallback_group_limit']==2


def test_single_procedure_does_not_fill_an_unrequested_second_group(fixture):
    pack,_=fixture;encoder=Encoder();query=Query('How should I remove and reconnect the fan connector?','2026-10-29')
    vector=encoder.encode(query.normalized);pool,_=retrieve((pack,),query,vector,candidate_wise=True)
    selected,_,diagnostic=coverage_context(pool,query,encoder,vector,(pack,),revision='v2')
    assert len(selected)==1 and len(encoder.calls)==1 and diagnostic['allocation_mode']=='whole-question'


def test_v2_requires_explicit_opt_in_and_blocks_multi_call_protocol(fixture):
    from product.packrag.structured_policy import TWO
    pack,_=fixture;registry=SessionRegistry();registry.activate(pack)
    with pytest.raises(RuntimeContractError,match='EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED'):
        PackRAG(registry,Encoder(),UnitTokenizer(),PLAIN_FR_V2,admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE_V2)
    with pytest.raises(RuntimeContractError,match='COVERAGE_REQUIRES_SINGLE_CALL_POLICY'):
        PackRAG(registry,Encoder(),UnitTokenizer(),TWO,admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE_V2,allow_development_context=True)


def test_v2_integrated_fallback_reaches_one_synthetic_generation(fixture):
    pack,_=fixture;registry=SessionRegistry();registry.activate(pack)
    class Generator(UnitTokenizer):
        metadata={'synthetic':True,'purpose':'contract-not-model-quality'}
        generation_policy=PLAIN_FR_V2
        def __init__(self):self.calls=0
        def generate(self,prompt):
            self.calls+=1
            assert len(prompt.evidence)==2
            return Generated('private</think>Consultez les précautions. [S1]\n\nSuivez la procédure documentée. [S2]',False,(),{})
    generator=Generator();encoder=Encoder()
    runtime=PackRAG(registry,encoder,generator,PLAIN_FR_V2,
        admission_profile=AdmissionProfile.DEVELOPMENT_COVERAGE_V2,allow_development_context=True)
    result=runtime.answer(Query('What tools and precautions apply to the fan and tube? Keep the two sets separate.','2026-10-29'))
    assert result['state']=='ANSWER_ACCEPTED' and generator.calls==1 and len(encoder.calls)==1
    assert result['development_context']['allocation_mode']=='explicit-two-group-fallback'
    assert len(result['selected'])==2

def test_v3_identifies_coordinated_topics_without_splitting_shared_actions():
    from product.packrag.coverage_context import coordinated_focus

    question = "Quelles sont la condition d’ancienneté et les tranches du barème ?"
    parts = coordinated_focus(question)
    assert [part.text for part in parts] == [
        "la condition d’ancienneté", "les tranches du barème "
    ]
    assert all(question[part.start:part.end] == part.text for part in parts)
    assert not coordinated_focus("Comment nettoyer et reconnecter le ventilateur ?")
