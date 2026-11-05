from dataclasses import replace
import tempfile
import pytest
from product.packrag.admission import AdmissionProfile,development_context
from product.packrag.config import RuntimeContractError
from product.packrag.generator_api import Generated
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.plain_policy import PLAIN_FR
from product.packrag.retrieval import Query,retrieve
from product.packrag.runtime import PackRAG
from product.tests.test_runtime_contracts import UnitEncoder,UnitTokenizer
from scripts.m5_synthetic_pack import build_pack


class PlainGenerator(UnitTokenizer):
    metadata={'synthetic_generator':True,'purpose':'contract-not-quality'}
    generation_policy=PLAIN_FR
    def __init__(self,truncated=False):self.calls=0;self.truncated=truncated
    def generate(self,prompt):
        self.calls+=1
        ids=[f'S{i}' for i,p in enumerate(prompt.representations,1) if 'quatorze' in p.text or 'favorables' in p.text]
        assert len(ids)==2,'The actual prompt lost a required qualification'
        return Generated('private</think>Le congé dure 14 semaines, sauf conditions plus favorables. '+''.join('['+s+']' for s in ids),
            self.truncated,(),dict(synthetic=True))


@pytest.fixture
def french_pack(tmp_path,monkeypatch):
    monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
    rule='La durée du congé de maternité est quatorze semaines.';condition='Sauf conditions plus favorables.'
    rows=[dict(id='rule',source='document',title='Maternité',article='152',parent='maternity',text=rule,start=0,end=len(rule)),
        dict(id='condition',source='document',title='Conditions',article='152',parent='maternity',text=condition,start=len(rule)+1,end=len(rule)+1+len(condition)),
        dict(id='repair',title='Débranchement',text="Débrancher l'appareil avant inspection."),
        dict(id='cover',title='Fermeture',text='Refermer le capot après inspection.')]
    path,key,ids=build_pack(tmp_path/'pack',rows,UnitEncoder(),language='fr',name='context-french')
    with VerifiedPack(path,[key],developer_mode=True) as pack:yield pack,ids


def runtime(pack,generator,**kwargs):
    registry=SessionRegistry();registry.activate(pack)
    return PackRAG(registry,UnitEncoder(),generator,PLAIN_FR,**kwargs)


def test_development_context_requires_explicit_opt_in(french_pack):
    pack,_=french_pack
    with pytest.raises(RuntimeContractError,match='EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED'):
        runtime(pack,PlainGenerator(),admission_profile=AdmissionProfile.DEVELOPMENT_RANKED)
    with pytest.raises(RuntimeContractError,match='EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED'):
        runtime(pack,PlainGenerator(),allow_development_context=True)


def test_natural_question_uses_real_retriever_and_preserves_legacy_gate(french_pack):
    pack,ids=french_pack;query=Query('Quelle est la durée du congé de maternité ?','2026-10-27')
    generator=PlainGenerator()
    old=runtime(pack,generator,admission_profile=AdmissionProfile.FOCUSED).answer(query)
    assert old['state']=='NO_RELEVANT_EVIDENCE' and generator.calls==0
    result=runtime(pack,generator,admission_profile=AdmissionProfile.DEVELOPMENT_RANKED,allow_development_context=True).answer(query)
    assert result['state']=='ANSWER_ACCEPTED' and generator.calls==1
    selected={r['chunk_id'] for r in result['selected']}
    assert {ids[0],ids[1]}<=selected
    scope=result['development_context'];assert scope['uncalibrated_roots']
    assert all(not x['original_gate_passed'] for x in scope['retrieval_pool'])
    assert result['grounded']['semantic_faithfulness']=='NOT_AUTOMATICALLY_VERIFIED'
    assert result['token_budget']['prefill']<=1024 and result['token_budget']['max_new']<=2048


def test_declared_parent_is_atomic_even_when_not_a_ranked_root(french_pack):
    pack,ids=french_pack;query=Query('congé maternité','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    root=next(c for c in candidates if c.chunk['chunk_id']==ids[0])
    candidates=[root]+[c for c in candidates if c is not root]
    selected,requirements,diagnostic=development_context(candidates,query,root_cap=1)
    assert {c.chunk['chunk_id'] for c in selected}==set(ids[:2])
    assert len(requirements[root.origin_key])==1 and diagnostic['required_companions']
    missing=[c for c in candidates if c.chunk['chunk_id']!=ids[1]]
    with pytest.raises(RuntimeContractError,match='REQUIRED_EVIDENCE_NOT_RETRIEVED'):development_context(missing,query,root_cap=1)


def test_explicit_requires_relation_is_retained_without_inferring_domain_roles(french_pack):
    pack,ids=french_pack;query=Query('inspection','2026-10-27')
    pack.relations=tuple(pack.relations)+(dict(from_chunk_id=ids[2],to_chunk_id=ids[3],relation_type='requires',provenance='curated',confidence=1.0),)
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    root=next(c for c in candidates if c.chunk['chunk_id']==ids[2])
    candidates=[root]+[c for c in candidates if c is not root]
    selected,requirements,_=development_context(candidates,query,root_cap=1)
    assert {c.chunk['chunk_id'] for c in selected}==set(ids[2:]) and requirements[root.origin_key]


def test_mutated_development_opt_in_cannot_reach_generation(french_pack):
    pack,_=french_pack;generator=PlainGenerator()
    runner=runtime(pack,generator,admission_profile=AdmissionProfile.DEVELOPMENT_RANKED,allow_development_context=True)
    class Changed(UnitEncoder):
        def encode(self,text):runner.allow_development_context=False;return super().encode(text)
    runner.encoder=Changed();result=runner.answer(Query('congé maternité','2026-10-27'))
    assert result['state']=='RUNTIME_PROFILE_CHANGED' and generator.calls==0


def test_incomplete_emission_does_not_become_an_answer(french_pack):
    pack,_=french_pack;generator=PlainGenerator(truncated=True)
    result=runtime(pack,generator,admission_profile=AdmissionProfile.DEVELOPMENT_RANKED,allow_development_context=True).answer(Query('congé maternité','2026-10-27'))
    assert result['state']=='GENERATION_UNUSABLE' and result['answer'] is None and not result['sources']


def test_cyclic_declared_requirements_terminate(french_pack):
    pack,ids=french_pack;query=Query('inspection','2026-10-27')
    pack.relations=tuple(dict(from_chunk_id=a,to_chunk_id=b,relation_type='requires',provenance='curated',confidence=1.0)
        for a,b in ((ids[2],ids[3]),(ids[3],ids[2])))
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    root=next(c for c in candidates if c.chunk['chunk_id']==ids[2]);candidates=[root]+[c for c in candidates if c is not root]
    selected,required,_=development_context(candidates,query,root_cap=1)
    assert len(selected)==2 and len(required[root.origin_key])==1


def test_uncalibrated_opt_in_does_not_admit_failed_calibrated_candidates(french_pack):
    pack,_=french_pack;query=Query('inspection','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    pack.manifest['calibration']['status']='CALIBRATED'
    selected,required,diagnostic=development_context(candidates,query)
    assert selected==[] and required=={} and diagnostic['roots']==[]


def test_required_group_over_four_chunks_stops_before_generation(tmp_path,monkeypatch):
    monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
    rows=[];offset=0
    for i in range(5):
        text='Congé de maternité, condition '+str(i)
        rows.append(dict(id=str(i),source='manual',title='Maternité',article='152',text=text,start=offset,end=offset+len(text)))
        offset+=len(text)+1
    path,key,_=build_pack(tmp_path/'oversized',rows,UnitEncoder(),language='fr',name='oversized-required-parent')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        generator=PlainGenerator()
        result=runtime(pack,generator,admission_profile=AdmissionProfile.DEVELOPMENT_RANKED,allow_development_context=True).answer(Query('congé maternité','2026-10-27'))
        assert result['state']=='INPUT_TOO_LONG' and generator.calls==0


def test_score_window_excludes_unrelated_roots_but_keeps_low_scoring_required_condition(french_pack):
    pack,ids=french_pack;query=Query('congé maternité','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    scores={ids[0]:.95,ids[1]:.30,ids[2]:.84,ids[3]:.83}
    candidates=[replace(c,dense_cosine=scores[c.chunk['chunk_id']]) for c in candidates]
    selected,requirements,diagnostic=development_context(candidates,query,dense_margin=.025)
    assert {c.chunk['chunk_id'] for c in selected}==set(ids[:2])
    assert [c.chunk['chunk_id'] for c in selected if c.relevant]==[ids[0]]
    assert requirements[diagnostic['roots'][0]] and diagnostic['required_companions']
    assert diagnostic['profile']==AdmissionProfile.DEVELOPMENT_FOCUSED.value


def test_dense_window_uses_actual_scores_even_when_fused_order_differs(french_pack):
    pack,ids=french_pack;query=Query('congé maternité','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    root=next(c for c in candidates if c.chunk['chunk_id']==ids[0]);other=next(c for c in candidates if c.chunk['chunk_id']==ids[2])
    pool=[replace(other,dense_cosine=.80),replace(root,dense_cosine=.95)]+[
        replace(c,dense_cosine=.30) for c in candidates if c not in (root,other)]
    selected,_,_=development_context(pool,query,dense_margin=.025)
    assert {c.chunk['chunk_id'] for c in selected}==set(ids[:2])


def test_exact_or_already_admitted_roots_survive_the_development_window(french_pack):
    pack,ids=french_pack;query=Query('inspection','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    candidate=next(c for c in candidates if c.chunk['chunk_id']==ids[2])
    pool=[replace(candidate,exact=True,relevant=True,dense_cosine=.20)]+[replace(c,dense_cosine=.95) for c in candidates if c is not candidate]
    selected,_,diagnostic=development_context(pool,query,dense_margin=.025)
    assert candidate.origin_key in diagnostic['roots'] and any(c.exact for c in selected)


@pytest.mark.parametrize('margin',[True,float('nan'),-0.1,1.1])
def test_invalid_score_window_cannot_silently_admit_context(french_pack,margin):
    pack,_=french_pack;query=Query('inspection','2026-10-27')
    candidates,_=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
    with pytest.raises(RuntimeContractError,match='INVALID_CONTEXT_SCORE_MARGIN'):development_context(candidates,query,dense_margin=margin)
