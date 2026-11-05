import pytest
from scripts.lfm3_direct_eval import direct_record


def response(text='جواب موثق [S1]',stop='eos'):
    return dict(content=text,tokens=[1,2,3],stop_type=stop,truncated=False,
        generation_settings=dict(n_predict=2048,temperature=.1,top_k=50,repeat_penalty=1.1,seed=0))


def test_off_mode_accepts_actual_final_without_inventing_a_closing_token():
    row=direct_record(response())
    assert row['complete'] and row['reasoning_tokens_including_closer']==0
    assert row['final_and_terminal_tokens']==3


@pytest.mark.parametrize('text',['<think>private</think>answer','answer <|im_start|>'])
def test_off_mode_that_reopens_control_is_not_completed(text):
    row=direct_record(response(text))
    assert not row['complete'] and row['final_only'] is None and row['reasoning_reopened']
    assert 'private' not in str(row)


def test_off_mode_does_not_hide_output_exhaustion():
    row=direct_record(response(stop='limit'))
    assert not row['complete'] and row['output_truncated']
