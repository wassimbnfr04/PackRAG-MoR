"""Signed synthetic compatibility/parent integration, no real-weight claim."""
from dataclasses import replace
from copy import deepcopy
import pytest
from kpack_builder.core import PackError
from product.packrag.config import RuntimeContractError, embedding_profile
from product.packrag.grounded_policy import GROUNDED
from product.packrag.generation_policy import QUOTES
from product.packrag.manifest import validate_manifest
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.retrieval import Query, retrieve
from product.packrag.prompt import prepare
from product.packrag.runtime import PackRAG
from product.packrag.generator_api import Generated
from product.tests.test_runtime_contracts import UnitEncoder, UnitTokenizer
from scripts.m5_synthetic_pack import build_pack


def rows(**change):
    return [dict(id='rule', source='same-source', title='Cobalt-Q', text='Disconnect Cobalt-Q power before inspection.',
                 aliases=['Cobalt-Q'], parent='inspection', start=0, end=44),
            dict(id='exception', source='same-source', title='Cobalt-Q', text='If the Cobalt-Q cover is damaged, stop and contact service.',
                 parent='inspection', start=45, end=105, **change)]


def test_new_signed_arabic_pack_selects_canonical_without_translation_and_old_profile_refuses(tmp_path):
    data=[dict(id='ar', title='حساس مرجان', text='افصل طاقة حساس مرجان وانتظر ١٢ دقيقة قبل فتح الغطاء.', aliases=['مرجان'])]
    path, public, _ = build_pack(tmp_path/'ar', data, UnitEncoder(), language='ar')
    with VerifiedPack(path, [public], developer_mode=True) as pack:
        query=Query('كيف أفتح غطاء حساس مرجان؟', '2026-10-24')
        candidates, ambiguous=retrieve((pack,),query,UnitEncoder().encode(query.normalized))
        assert not ambiguous
        prompt=prepare(query,(pack.identity,),candidates,UnitTokenizer(),GROUNDED)
        assert prompt.representations[0].language=='ar' and prompt.representations[0].text==data[0]['text']
        with pytest.raises(RuntimeContractError,match='UNSUPPORTED_GENERATOR_COMPATIBILITY'):
            prepare(query,(pack.identity,),candidates,UnitTokenizer(),QUOTES)
        registry=SessionRegistry();registry.activate(pack)
        backend=UnitTokenizer();backend.metadata={'test':'no-inference'}
        assert PackRAG(registry,UnitEncoder(),backend,QUOTES).answer(query)['state']=='UNSUPPORTED_GENERATOR_COMPATIBILITY'
        legacy=deepcopy(pack.manifest);legacy['schema_version']='1.0';legacy['generator_compatibility']['core_api']='1.x'
        with pytest.raises(PackError):validate_manifest(legacy,embedding_profile(),True)
        legacy['generator_compatibility']['preferred_generator_language']='en'
        validate_manifest(legacy,embedding_profile(),True)
        wrong=deepcopy(pack.manifest);wrong['generator_compatibility']['preferred_generator_language']='fr'
        with pytest.raises(PackError):validate_manifest(wrong,embedding_profile(),True)


def test_parent_expansion_only_admitted_eligible_identity_order_and_budgets(tmp_path):
    path, public, ids=build_pack(tmp_path/'parent',rows(),UnitEncoder())
    with VerifiedPack(path,[public],developer_mode=True) as pack:
        q=Query('Cobalt-Q inspection','2026-10-24')
        candidates,_=retrieve((pack,),q,UnitEncoder().encode(q.normalized))
        # Force root ahead and give the companion no retrieval utility; it still
        # must retain its identity and not invent a relevance flag.
        candidates=[replace(next(c for c in candidates if c.chunk['chunk_id']==cid),final_rank=i+1)
                    for i,cid in enumerate(reversed(ids))]
        prompt=prepare(q,(pack.identity,),candidates,UnitTokenizer(),GROUNDED)
        assert [c.chunk['chunk_id'] for c in prompt.evidence]==ids
        assert prompt.parent_evidence[0].state=='COMPLETE_DECLARED_PARENT'
        assert all(c.parent_scope=='complete-declared-parent' for c in prompt.evidence)
        partial=prepare(q,(pack.identity,),candidates[:1],UnitTokenizer(),GROUNDED)
        assert partial.parent_evidence[0].state=='PARENT_MEMBER_NOT_ADMITTED'
        assert partial.evidence[0].parent_scope=='partial'


@pytest.mark.parametrize('mod,expected', [({'start':None},'UNKNOWN_DOCUMENT_ORDER'),
    ({'start':10},'OVERLAPPING_DOCUMENT_OFFSETS'), ({'parent':None},'NO_PARENT_METADATA')])
def test_parent_metadata_never_invents_document_order(tmp_path,mod,expected):
    data=rows();data[1].update(mod)
    if expected=='NO_PARENT_METADATA':data[0]['parent']=None
    path,public,_=build_pack(tmp_path/'pack',data,UnitEncoder())
    with VerifiedPack(path,[public],developer_mode=True) as pack:
        q=Query('Cobalt-Q inspection','2026-10-24')
        candidates,_=retrieve((pack,),q,UnitEncoder().encode(q.normalized))
        prompt=prepare(q,(pack.identity,),candidates,UnitTokenizer(),GROUNDED)
        assert expected in {d.state for d in prompt.parent_evidence}


def test_old_profile_prompt_is_unchanged_for_v1_pack(tmp_path):
    path,public,_=build_pack(tmp_path/'old',rows(),UnitEncoder(),schema='1.0')
    with VerifiedPack(path,[public],developer_mode=True) as pack:
        q=Query('Cobalt-Q inspection','2026-10-24');c,_=retrieve((pack,),q,UnitEncoder().encode(q.normalized))
        p=prepare(q,(pack.identity,),c,UnitTokenizer(),QUOTES)
        assert p.parent_evidence==() and all(v.parent_scope=='unassessed' for v in p.evidence)


def test_parent_completion_does_not_bypass_eligibility(tmp_path):
    data=rows();data[1]['until']='2026-01-01'
    path,public,ids=build_pack(tmp_path/'expired',data,UnitEncoder())
    with VerifiedPack(path,[public],developer_mode=True) as pack:
        q=Query('Cobalt-Q inspection','2026-10-24');c,_=retrieve((pack,),q,UnitEncoder().encode(q.normalized))
        p=prepare(q,(pack.identity,),c,UnitTokenizer(),GROUNDED)
        assert [v.chunk['chunk_id'] for v in p.evidence]==ids[:1]
        assert p.parent_evidence[0].state=='PARENT_MEMBER_NOT_ADMITTED'


def test_parent_atomic_budget_and_missing_parent_never_group_other_source(tmp_path):
    from product.packrag.parent_evidence import capture_groups,expand
    from product.packrag.evidence import freeze_candidate
    data=rows()
    path,public,ids=build_pack(tmp_path/'budget',data,UnitEncoder())
    with VerifiedPack(path,[public],developer_mode=True) as pack:
        q=Query('Cobalt-Q inspection','2026-10-24');c,_=retrieve((pack,),q,UnitEncoder().encode(q.normalized))
        frozen=[freeze_candidate(v) for v in c]
        selected,decisions=expand(frozen[:1],frozen,capture_groups(c),lambda trial:(500,700),
            chunk_cap=4,evidence_cap=499,prefill_cap=1536)
        assert len(selected)==1 and selected[0].parent_scope=='partial'
        assert decisions[0].state=='PARENT_OVER_BUDGET'
