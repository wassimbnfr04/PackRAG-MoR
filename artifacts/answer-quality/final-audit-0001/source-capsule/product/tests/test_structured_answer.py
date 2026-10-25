"""Generic contracts; no answer-string grading of actual model generations."""
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
import json
from pathlib import Path
import zipfile
import pytest
from nacl.signing import SigningKey

from kpack_builder.core import sha,key_id,canonical
from kpack_builder.research import write_archive
from product.packrag.config import RuntimeContractError
from product.packrag.evidence import freeze_candidate
from product.packrag.evidence_structure import EvidenceBundle,load,compile_bundles,PATH,closure
from product.packrag.packs import VerifiedPack
from product.packrag.structured_output import question_parts,decode,validate_selection,validate_answer,grammar
from product.packrag.structured_policy import ONE,TWO,SELECT,EXPLAIN,allowed_phase
from product.tests.test_m5b_admission import fixture_pack


def bundle(text='الراحة مدفوعة الأجر',identifier='B1'):
    return EvidenceBundle(identifier,('unit',),('S1',),text)


@pytest.mark.parametrize('question',[
    'هل الراحة مدفوعة؟','ما الحق؛ ثم ما النسبة؟','اشرح الحق، ثم حدد القيمة غير المقدمة.',
    'What is supported; then what is missing?', '😀 عمري14سنة؛ ثم ما الشرط؟',
    'أ؛ ثم ب؛ ثم ج؛ ثم د؛ ثم هـ؛ ثم و',
])
def test_parts_anchor_every_original_character(question):
    parts=question_parts(question)
    assert ''.join(p.text for p in parts)==question
    assert len(parts)<=4 and all(p.text==question[p.start:p.end] for p in parts)
    assert all(a.end==b.start for a,b in zip(parts,parts[1:]))


def test_partial_message_can_only_quote_a_real_question_part():
    q='هل الراحة مدفوعة؛ ثم ما النسبة؟';parts=question_parts(q)
    obj=dict(claims=[dict(part='Q1',text='الراحة مدفوعة الأجر',ids=['B1'])],missing=['Q2'])
    out=validate_answer(obj,q,parts,[bundle()])
    assert out.state=='ANSWER_PARTIAL'
    assert parts[1].text.strip() in out.text and 'GAP:' not in out.text
    assert out.citations==('S1',)
    with pytest.raises(RuntimeContractError):
        validate_answer(dict(obj,missing=['invented-topic']),q,parts,[bundle()])


@pytest.mark.parametrize('obj',[
    {'claims':[],'missing':[]},
    {'claims':[{'part':'Q2','text':'الراحة مدفوعة','ids':['B1']}],'missing':[]},
    {'claims':[{'part':[],'text':'الراحة مدفوعة','ids':['B1']}],'missing':[]},
    {'claims':[{'part':'Q1','text':'الراحة مدفوعة','ids':['B9']}],'missing':[]},
    {'claims':[{'part':'Q1','text':'الراحة مدفوعة','ids':['B1']}],'missing':['Q1']},
    {'claims':[{'part':'Q1','text':'الراحة مدفوعة','ids':['B1']}],'missing':[],'gap':'invented'},
])
def test_unknown_or_incomplete_claims_fail_closed(obj):
    with pytest.raises(RuntimeContractError):validate_answer(obj,'هل الراحة مدفوعة؟',question_parts('هل الراحة مدفوعة؟'),[bundle()])


def test_quantity_and_language_checks_still_apply():
    q='ما مدة الإخطار؟';parts=question_parts(q)
    with pytest.raises(RuntimeContractError,match='quantity'):
        validate_answer(dict(claims=[dict(part='Q1',text='المدة اثنا عشر يوما',ids=['B1'])],missing=[]),q,parts,[bundle('الإخطار ثمانية أيام')])
    good=validate_answer(dict(claims=[dict(part='Q1',text='المدة 8 أيام',ids=['B1'])],missing=[]),q,parts,[bundle('الإخطار ثمانية أيام')])
    assert good.state=='ANSWER_ACCEPTED' and good.provenance
    with pytest.raises(RuntimeContractError,match='LANGUAGE'):
        validate_answer(dict(claims=[dict(part='Q1',text='Eight days',ids=['B1'])],missing=[]),q,parts,[bundle('الإخطار ثمانية أيام')])


def test_exact_question_echo_is_not_a_supported_claim():
    q='هل الراحة مدفوعة؟'
    with pytest.raises(RuntimeContractError,match='QUESTION_ECHO'):
        validate_answer(dict(claims=[dict(part='Q1',text=q,ids=['B1'])],missing=[]),q,question_parts(q),[bundle()])


def test_selection_empty_missing_and_unknown_ids():
    p=question_parts('هل الراحة مدفوعة؟');b=[bundle()]
    assert validate_selection(dict(selections=[],missing=['Q1']),p,b)==({},('Q1',))
    assert validate_selection(dict(selections=[dict(part='Q1',ids=['B1'])],missing=[]),p,b)==({'Q1':('B1',)},())
    with pytest.raises(RuntimeContractError):validate_selection(dict(selections=[dict(part='Q1',ids=['B99'])],missing=[]),p,b)


def test_phase_budget_graph_is_bounded():
    assert ONE.generated==1536 and ONE.reasoning_budget_tokens==256
    assert SELECT.generated+EXPLAIN.generated==1536
    assert SELECT.reasoning_budget_tokens==128 and EXPLAIN.reasoning_budget_tokens==256
    assert allowed_phase(ONE,ONE) and allowed_phase(TWO,SELECT) and allowed_phase(TWO,EXPLAIN)
    assert not allowed_phase(ONE,SELECT) and not allowed_phase(TWO,ONE)


def test_duplicate_keys_truncation_and_foreign_protocol():
    with pytest.raises(RuntimeContractError):decode('</think>{"claims":[],"claims":[],"missing":[]}',False)
    with pytest.raises(RuntimeContractError,match='UNUSABLE'):decode('</think>{}',True)
    with pytest.raises(RuntimeContractError,match='PROTOCOL'):
        validate_answer(dict(claims=[dict(part='Q1',text='ANSWER: الراحة مدفوعة [S1]',ids=['B1'])],missing=[]),'هل الراحة مدفوعة؟',question_parts('هل الراحة مدفوعة؟'),[bundle()])
    generated=grammar(question_parts('هل الراحة مدفوعة؟'),[bundle()])
    assert 'chars ::=' in generated and 'missing' in generated and 'B1' in generated


def signed_structure(tmp_path,mutate=None):
    path,key,_=fixture_pack(tmp_path/'original')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        manifest=deepcopy(pack.manifest);rows=pack.chunks
        data=dict(schema='evidence-structure-v1',offsets='unicode-scalar-v1',review='DEVELOPMENT_ASSISTANT_NOT_INDEPENDENT',units=[])
        for i,r in enumerate(rows):
            text=r['canonical_text'];data['units'].append(dict(id='u'+str(i),chunk_id=r['chunk_id'],chunk_sha256=r['text_sha256'],start=0,end=len(text),text_sha256=r['text_sha256'],role='rule',group='g',scope='',requires=['u1'] if i==0 else [],order=i,expose=True))
    if mutate:mutate(data)
    with zipfile.ZipFile(path) as z:payloads={f['path']:z.read(f['path']) for f in manifest['files']}
    payloads[PATH]=canonical(data);signer=SigningKey.generate();public=bytes(signer.verify_key)
    manifest['publisher']['key_id']=key_id(public)
    result=tmp_path/'annotated.kpack';write_archive(result,manifest,payloads,signer)
    return result,public


def frozen(pack,rows):
    from product.packrag.retrieval import Candidate
    return [freeze_candidate(Candidate(pack,r,True,1,1,1.,1.,True,origins=(pack.identity,),final_rank=i),preferred_language='ar') for i,r in enumerate(rows,1)]


def test_signed_companions_preserve_source_and_no_unadmitted_expansion(tmp_path):
    path,key=signed_structure(tmp_path)
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        u=load(pack);assert len(closure('u0',u))==2
        bundles,catalog=compile_bundles((pack,),frozen(pack,pack.chunks))
        assert len(bundles[0].sources)==2 and pack.chunks[1]['canonical_text'] in bundles[0].text
        with pytest.raises(RuntimeContractError,match='COMPANION_NOT_ADMITTED'):
            compile_bundles((pack,),frozen(pack,pack.chunks[:1]))
        with pytest.raises(RuntimeContractError,match='COMPANION_NOT_ADMITTED'):
            compile_bundles((pack,),frozen(pack,pack.chunks[:1]),whole=True)


@pytest.mark.parametrize('mutate',[
    lambda d:d['units'][0].update(text_sha256='0'*64),
    lambda d:d['units'][0].update(start=-1),
    lambda d:d['units'][0].update(requires=['missing']),
    lambda d:d['units'][0].update(scope='fabricated applicability'),
    lambda d:d['units'][0].update(role='execute_python'),
])
def test_even_signed_invalid_annotation_is_rejected(tmp_path,mutate):
    path,key=signed_structure(tmp_path,mutate)
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        with pytest.raises(RuntimeContractError,match='INVALID_EVIDENCE_STRUCTURE'):load(pack)


def test_no_annotations_retains_complete_canonical_groups(tmp_path):
    path,key,_=fixture_pack(tmp_path/'original')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        bundles,_=compile_bundles((pack,),frozen(pack,pack.chunks))
        assert {b.text for b in bundles}=={r['canonical_text'] for r in pack.chunks}


def test_actual_small_fixture_spans_and_scopes_are_source_bound():
    from scripts.answer_quality_prepare import annotations
    from scripts.m5b_answer_smoke import FIXTURE
    with VerifiedPack(FIXTURE/'development.kpack',[(FIXTURE/'public-key.raw').read_bytes()],developer_mode=True) as pack:
        data=annotations(pack.chunks);by={u['id']:u for u in data['units']}
        assert by['a184-non-agri:base']['scope']!=by['a184-agri:base']['scope']
        assert 'a152:favourable' in by['a152:base']['requires']
        assert 'a14-cdd:favourable' in by['a14-cdi:employee']['requires']
        for unit in data['units']:
            text=pack.by_id[unit['chunk_id']]['canonical_text']
            assert unit['scope'] in text
            assert sha(text[unit['start']:unit['end']].encode('utf8'))==unit['text_sha256']
