import pytest
from scripts.lfm3_budget_eval import body,emission


@pytest.mark.parametrize('cap,context',[(2048,3072),(4096,6144),(6144,8192)])
def test_higher_budgets_keep_actual_headroom_without_a_fake_reasoning_cap(cap,context):
    request=body(list(range(1024)),cap,context)
    assert len(request['prompt'])+request['n_predict']<=context
    assert 'reasoning_budget_tokens' not in request and 'generation_prompt' not in request


def test_higher_budget_uses_natural_closer_and_drops_private_trace():
    response=dict(content='private analysis</think>answer [S1]',tokens=[1,42,7],stop_type='eos',truncated=False,
        generation_settings=dict(n_predict=4096,temperature=.1,top_k=50,repeat_penalty=1.1,seed=0))
    row=emission(response,42,4096)
    assert row['complete'] and row['final_only']=='answer [S1]' and 'private analysis' not in str(row)
    response['stop_type']='limit';assert not emission(response,42,4096)['complete']
