"""Actual budget allocation and end-state contracts for the MSA host diagnosis."""
import pytest
from product.packrag.config import RuntimeContractError
from scripts.answer_quality_msa import request_body,emission,messages,SYSTEM


@pytest.mark.parametrize('cap',[256,1024])
def test_common_total_preserves_final_headroom_and_fixed_sampler(cap):
    body=request_body(tuple(range(1024)),cap)
    assert len(body['prompt'])+body['n_predict']==3072
    assert body['n_predict']==2048 and body['n_predict']-(1024+4)>=1020
    assert (body['temperature'],body['repeat_penalty'],body['seed'],body['samplers'])==(0,1,0,['temperature'])
    assert body['reasoning_budget_tokens']==cap and not any(k.startswith('grammar') for k in body)


@pytest.mark.parametrize('tokens,cap',[(range(1025),256),([],256),([1],512)])
def test_invalid_context_or_unfrozen_budget_cannot_invoke_native(tokens,cap):
    with pytest.raises(RuntimeContractError):request_body(tokens,cap)


def test_natural_reasoning_end_is_distinct_from_forced_end_and_final_exhaustion():
    make=lambda n,stop='eos':dict(tokens=[1]*n+[99,2],content='</think>جواب',stop_type=stop,timings={})
    natural=emission(make(80),99,256)
    forced=emission(make(256),99,256)
    limited=emission(make(256,'limit'),99,256)
    assert natural['reasoning_end']=='NATURAL_BEFORE_CAP' and natural['reasoning_partition']==81
    assert forced['reasoning_end']=='BUDGET_FORCED' and not forced['truncated']
    assert limited['reasoning_end']=='BUDGET_FORCED' and limited['truncated']
    with pytest.raises(RuntimeContractError):emission(make(700),99,256)


def test_empty_source_probe_is_explicit_and_never_fabricates_reference():
    q='ما النسبة؟';user,evidence=messages(q,[])
    assert q in user and 'لا توجد مقتطفات' in evidence and '[S1]' not in user
    assert 'العربية الفصحى' in SYSTEM


def test_fast_per_case_checks_cover_configuration_while_final_checks_cover_history(tmp_path,monkeypatch):
    import json
    from scripts import answer_quality_msa as module
    from product.packrag.config import file_sha
    monkeypatch.setattr(module,'ROOT',tmp_path)
    history=tmp_path/'artifacts/old.txt';history.parent.mkdir();history.write_text('old')
    config=tmp_path/'product/config/p.json';config.parent.mkdir(parents=True);config.write_text('pin')
    cases=tmp_path/'cases.json';cases.write_text('[]')
    data=dict(system=SYSTEM,cases_sha256=file_sha(cases),protected={p.relative_to(tmp_path).as_posix():file_sha(p) for p in (history,config)})
    (tmp_path/'frozen.json').write_text(json.dumps(data))
    history.write_text('changed')
    module.verify(tmp_path,full=False)
    with pytest.raises(RuntimeContractError):module.verify(tmp_path)
    config.write_text('changed')
    with pytest.raises(RuntimeContractError):module.verify(tmp_path,full=False)
