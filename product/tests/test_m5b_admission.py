"""Signed research-schema and adjacent admission contracts, not model scores."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import hashlib
import numpy as np
import pytest

from kpack_builder.core import PackError,sha
from kpack_builder.research import build_pack,windows
from product.packrag.calibration import fit,admits,validate_split
from product.packrag.config import embedding_profile,RuntimeContractError
from product.packrag.generation_policy import BASELINE,QUOTES
from product.packrag.grounded_policy import GROUNDED
from product.packrag.manifest import validate_manifest
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import retrieve,AR_RETRIEVAL,RetrievalPolicy,scope_sources
from product.packrag.runtime import PackRAG


class Encoder:
    """Declared simulated unit-test vectors, not Granite measurements."""
    tokenizer=SimpleNamespace(encode=lambda text,add_special_tokens=True:SimpleNamespace(ids=list(range(len(text.split())+2))))
    def encode(self,text):
        v=np.zeros(384,dtype=np.float32);v[0]=1
        return v


def labelled(role,group,positive=.9,negative=.5):
    return dict(role=role,author='DEVELOPMENT test fixture',cases=[dict(id=group,group=group,question=group,candidates=[
        dict(gold=True,exact=False,dense_cosine=positive,sparse_rank=1,dense_rank=1,coverage=.7),
        dict(gold=False,exact=False,dense_cosine=negative,sparse_rank=2,dense_rank=2,coverage=.2)])])


def fixture_pack(directory,*,calibration=None,two=False,normalizer='ar-norm-v1'):
    sources=[dict(source_id='s1',title='اختبار اصطناعي',publisher='DEVELOPMENT',retrieved_at='2026-10-25',language='ar',
                  sha256_original=sha(b's1'),license='CC0-1.0 synthetic fixture',redistribution_allowed=1,source_type='synthetic',legal_status='n/a')]
    rows=[dict(id='one',source_id='s1',article='1',text='المادة 1 العطلة السنوية مؤدى عنها',title='اختبار',locator='المادة 1',instrument_aliases=['مدونة التجربة','القانون 65.99']),
          dict(id='two',source_id='s1',article='2',text='المادة 2 حقوق الراحة الأسبوعية',title='اختبار',locator='المادة 2')]
    if two:
        sources.append(dict(sources[0],source_id='s2',sha256_original=sha(b's2')))
        rows.append(dict(rows[0],id='other',source_id='s2',instrument_aliases=['قواعد أخرى','القانون 99.01']))
    return build_pack(directory,rows,sources,Encoder(),pack_id='org.packrag.m5b.test',calibration=calibration,normalizer_id=normalizer)


def test_fitted_threshold_split_and_unmet_objective():
    a=labelled('DEVELOPMENT_FIT','a');b=labelled('DEVELOPMENT_VALIDATION','b')
    result=fit(a,b)
    assert result['status']=='DEVELOPMENT_CALIBRATED'
    assert result['fit']['precision']==1 and result['validation']['recall']==1
    assert admits(a['cases'][0]['candidates'][0],result['parameters'])
    assert not admits(a['cases'][0]['candidates'][1],result['parameters'])
    assert result['independent_validation'] is False
    impossible=labelled('DEVELOPMENT_FIT','a',positive=.5,negative=.5)
    impossible['cases'][0]['candidates'][1]=dict(impossible['cases'][0]['candidates'][0],gold=False)
    assert fit(impossible,b)['status']=='FIT_OBJECTIVE_UNMET'


@pytest.mark.parametrize('key',['id','group','question'])
def test_no_paraphrase_or_question_or_id_leakage(key):
    a=labelled('DEVELOPMENT_FIT','a');b=labelled('DEVELOPMENT_VALIDATION','b')
    b['cases'][0][key]=a['cases'][0][key]
    with pytest.raises(ValueError,match='LEAKAGE'):
        validate_split(a,b)


def test_complete_embedding_windows_no_prefix_clipping():
    text=' '.join('word'+str(i) for i in range(1300))
    spans=windows(text,lambda x:x,Encoder.tokenizer)
    assert len(spans)==3
    assert ''.join(text[w['start']:w['end']] for w in spans)==text
    assert all(w['tokens']<=512 for w in spans)
    assert all(a['end']==b['start'] for a,b in zip(spans,spans[1:]))


def test_signed_v12_uncalibrated_exact_scope_and_ambiguity(tmp_path):
    path,key,_=fixture_pack(tmp_path/'pack',two=True)
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        vector=Encoder().encode('')
        q=Query('المادة 1','2021-02-09')
        assert retrieve((pack,),q,vector)[1] is True
        q=Query('للمادة 1 من القانون 65.99','2021-02-09')
        candidates,ambiguous=retrieve((pack,),q,vector)
        assert not ambiguous
        assert {c.chunk['source_id'] for c in candidates}=={'s1'}
        assert [c.chunk['chunk_id'] for c in candidates if c.exact]==['one']
        assert all(c.relevant==c.exact for c in candidates)
        natural,_=retrieve((pack,),Query('العطلة السنوية','2021-02-09'),vector)
        assert natural and not any(c.relevant for c in natural)
        instrument_only,_=retrieve((pack,),Query('مدونة التجربة','2021-02-09'),vector)
        assert not any(c.exact for c in instrument_only)
        unknown,_=retrieve((pack,),Query('المادة 1 من القانون 88.88','2021-02-09'),vector)
        assert not unknown


def test_signed_development_calibration_requires_mode_and_matching_profile(tmp_path):
    cal=fit(labelled('DEVELOPMENT_FIT','a'),labelled('DEVELOPMENT_VALIDATION','b'))
    path,key,_=fixture_pack(tmp_path/'pack',calibration=cal)
    with pytest.raises(PackError,match='developer mode'):
        VerifiedPack(path,[key])
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        assert pack.manifest['calibration']['status']=='DEVELOPMENT_CALIBRATED'
        with pytest.raises(RuntimeContractError,match='NORMALIZER_PROFILE_MISMATCH'):
            retrieve((pack,),Query('العطلة','2021-02-09'),Encoder().encode(''),RetrievalPolicy('ar-ortho-v1'))
        with pytest.raises(RuntimeContractError,match='CALIBRATION_PROFILE_MISMATCH'):
            retrieve((pack,),Query('العطلة','2021-02-09'),Encoder().encode(''),RetrievalPolicy(method='sparse'))
        bad=deepcopy(pack.manifest);bad['retrieval']['normalizer_id']='unknown'
        with pytest.raises(PackError):
            validate_manifest(bad,embedding_profile(),True)


def test_signed_search_field_must_match_normalizer_not_just_its_label(tmp_path):
    import sqlite3
    from product.packrag.database import validate_database
    path,key,_=fixture_pack(tmp_path/'pack')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        with sqlite3.connect(tmp_path/'pack/knowledge.sqlite') as db:
            db.execute("UPDATE chunks SET search_text='unrelated' WHERE chunk_id='one'")
            db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
        with pytest.raises(PackError,match='Search text/normalizer mismatch'):
            validate_database(tmp_path/'pack/knowledge.sqlite',pack.manifest,developer_mode=True)


def test_numeric_nan_and_unlabelled_relevance_data_cannot_be_fitted():
    a=labelled('DEVELOPMENT_FIT','a');b=labelled('DEVELOPMENT_VALIDATION','b')
    a['cases'][0]['candidates'][0]['dense_cosine']=float('nan')
    with pytest.raises(ValueError,match='INVALID_RELEVANCE_FEATURE'):
        fit(a,b)


class Generator:
    generation_policy=GROUNDED
    metadata={'test':'simulated-not-actual-model'}
    def tokenize(self,text,*,add_special):
        return list(range(len(text.split())+1))
    def render_tokens(self,system,user):
        return self.tokenize(system+' '+user,add_special=False)
    def generate(self,prompt):
        from product.packrag.generator_api import Generated
        return Generated('</think>ANSWER:\nالعطلة السنوية مؤدى عنها [S1]\nQUOTES:\nU1 [S1]',False,(),{})


def test_opt_in_runtime_adjacent_flow_and_legacy_refusal(tmp_path):
    path,key,_=fixture_pack(tmp_path/'pack')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack)
        q=Query('حسب المادة 1 هل العطلة مؤدى عنها؟','2021-02-09')
        old=PackRAG(registry,Encoder(),Generator(),GROUNDED).answer(q)
        assert old['state']=='UNSUPPORTED_RETRIEVAL_COMPATIBILITY'
        result=PackRAG(registry,Encoder(),Generator(),GROUNDED,retrieval_policy=AR_RETRIEVAL).answer(q)
        assert result['state']=='ANSWER_ACCEPTED'
        assert result['sources'] and result['retrieval_profile']['development_only']
        assert all(c['relevant'] for c in result['selected'])
        assert len(result['selected'])==1
        assert result['selected'][0]['exact']
        assert PackRAG(registry,Encoder(),Generator(),BASELINE).answer(q)['state']=='UNSUPPORTED_GENERATOR_COMPATIBILITY'
