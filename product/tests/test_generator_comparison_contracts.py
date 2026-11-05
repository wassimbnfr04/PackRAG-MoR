"""Comparison budget and final-output boundary checks, without loading weights."""
import pytest
from scripts.improvement_generator_compare import body, final_record


@pytest.mark.parametrize('length',[1,583,1536])
def test_non_thinking_comparison_keeps_context_headroom(length):
    tokens=list(range(length));request=body(tokens)
    assert request['prompt']==tokens and request['prompt'] is not tokens
    assert len(tokens)+request['n_predict']<=3072
    assert 'reasoning_budget_tokens' not in request and 'grammar' not in request
    assert request['cache_prompt'] is False


@pytest.mark.parametrize('tokens',[[],list(range(1537))])
def test_invalid_prefill_is_not_submitted(tokens):
    with pytest.raises(ValueError):body(tokens)


@pytest.mark.parametrize('text',['<think>private fragment','text </think>','<|im_start|>bad'])
def test_reopened_control_output_never_becomes_a_final(text):
    row=final_record(dict(content=text,tokens=[1,2],stop_type='eos',truncated=False))
    assert row['final_only'] is None and row['control_markers_in_output']
    assert len(row['raw_output_sha256'])==64
    assert text not in str(row)


def test_incomplete_output_cannot_be_reported_as_complete():
    row=final_record(dict(content='unfinished answer',tokens=[1],stop_type='limit',truncated=False))
    assert row['truncated'] is True
    with pytest.raises(RuntimeError):final_record(dict(content='x',tokens=[1],stop_type='cancelled'))


def test_greedy_contrast_does_not_change_prompt_or_generation_budget():
    vendor=body([1,2,3]);greedy=body([1,2,3],'greedy')
    changed={key for key in vendor if vendor[key]!=greedy[key]}
    assert changed=={'samplers','temperature','top_k','presence_penalty'}
    assert greedy['presence_penalty']==0 and greedy['repeat_penalty']==1
    assert greedy['samplers']==['temperature']


def test_layout_contrast_changes_no_sampling_or_budget_setting():
    assert body([1,2,3],'layout')==body([1,2,3],'greedy')


def test_layout_contrast_preserves_complete_verified_sources(tmp_path,monkeypatch):
    import json,tempfile
    from pathlib import Path
    from product.packrag.packs import VerifiedPack
    from product.packrag.evidence_layout import letters
    from scripts.improvement_generator_compare import layout_cases
    monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
    root=Path(__file__).resolve().parents[2]
    inputs=root/'artifacts/answer-quality/inputs-0003'
    cases=json.loads((root/'artifacts/answer-quality/msa-budget-0002/cases.json').read_text(encoding='utf8'))
    cases=[c for c in cases if c['id'] in ('F02','F08')]
    with VerifiedPack(inputs/'annotated.kpack',[(inputs/'public-key.raw').read_bytes()],developer_mode=True) as pack:
        changed=layout_cases(cases,pack)
    for before,after in zip(cases,changed,strict=True):
        assert after['question']==before['question'] and after['sources']==before['sources']
        assert letters(after['user_message'])==letters(before['user_message'])
        assert after['user_message']!=before['user_message']
        assert all(view['applied'] and view['spans'] for view in after['source_views'])


def test_bounded_thinking_has_actual_context_room_and_no_penalty():
    request=body(list(range(1536)),'thinking512')
    assert len(request['prompt'])+request['n_predict']==3072
    assert request['reasoning_budget_tokens']==512
    assert request['generation_prompt']=='<think>\n'
    assert request['presence_penalty']==0 and request['temperature']==0


def test_hidden_thinking_text_is_not_kept_in_final_record():
    row=final_record(dict(content='private analysis</think>supported final [S1]',tokens=[1,42,7,8],
        stop_type='eos',truncated=False),True,42)
    assert row['reasoning_partition']==2
    assert row['final_only']=='supported final [S1]'
    assert 'private analysis' not in str(row)


def test_thinking_that_reopens_or_exceeds_budget_is_not_a_valid_final():
    row=final_record(dict(content='private</think><think>reopened',tokens=[1,42,7],stop_type='eos'),True,42)
    assert row['final_only'] is None
    with pytest.raises(RuntimeError):final_record(dict(content='x</think>y',tokens=[1]*516+[42],stop_type='eos'),True,42)
