"""Research transport must not turn partial/hidden generation into a good answer."""
import pytest
from scripts.lfm3_eval import final_record, request_body, safe_capture


def response(text='private reasoning</think>final [S1]', ids=None, stop='eos'):
    return dict(content=text, tokens=[1,42,7,8] if ids is None else ids,
        stop_type=stop, truncated=False, generation_settings=dict(n_predict=2048,
        temperature=.1, top_k=50, repeat_penalty=1.1, reasoning_budget_tokens=1024, seed=0))


def test_no_hidden_reasoning_in_saved_comparison():
    row=final_record(response(),42)
    assert row['complete'] and row['final_only']=='final [S1]'
    assert row['reasoning_tokens_including_closer']==2
    assert 'private reasoning' not in str(row)


@pytest.mark.parametrize('text',['private analysis without closing','private</think><think>reopened',
    'private</think>answer <|im_start|>'])
def test_malformed_control_cannot_be_reviewed_as_completed_final(text):
    row=final_record(response(text),42)
    assert row['final_only'] is None and not row['complete']


def test_eos_and_input_and_output_truncation_are_distinct():
    row=final_record(response(stop='limit'),42)
    assert row['output_truncated'] and not row['complete'] and not row['input_truncated']
    data=response();data['truncated']=True
    row=final_record(data,42)
    assert row['input_truncated'] and not row['complete'] and not row['output_truncated']


def test_sampler_echo_and_native_budget_are_required():
    data=response();data['generation_settings']['repeat_penalty']=1
    with pytest.raises(RuntimeError,match='echoed'):final_record(data,42)
    with pytest.raises(RuntimeError,match='complete'):final_record(response(ids=[1,2]),42)
    assert final_record(response(ids=[1]*1030+[42]),42)['complete']
    with pytest.raises(RuntimeError,match='emitted'):final_record(response(ids=[1]*2048+[42]),42)


def test_current_native_api_can_omit_budget_echo_but_not_sampler_echo():
    data=response();del data['generation_settings']['reasoning_budget_tokens']
    assert final_record(data,42)['complete']


def test_final_capture_survives_a_later_guard_rejection_without_saving_reasoning():
    data=response();data['generation_settings']['repeat_penalty']=1
    captured=safe_capture(data,42)
    with pytest.raises(RuntimeError):final_record(data,42)
    assert captured['final_only']=='final [S1]'
    assert 'private reasoning' not in str(captured)


@pytest.mark.parametrize('count',[1,1024])
def test_total_budget_has_context_headroom_and_no_source_clipping(count):
    tokens=list(range(count));body=request_body(tokens)
    assert body['prompt']==tokens and body['prompt'] is not tokens
    assert len(tokens)+body['n_predict']<=3072
    assert 'reasoning_budget_tokens' not in body and body['temperature']==.1
    assert body['cache_prompt'] is False and 'grammar' not in body


@pytest.mark.parametrize('tokens',[[],list(range(1025))])
def test_overlong_prompt_is_rejected_before_inference(tokens):
    with pytest.raises(ValueError):request_body(tokens)
