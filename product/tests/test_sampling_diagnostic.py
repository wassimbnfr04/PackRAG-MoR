"""Guard the independent sampling diagnostic's variable isolation and input budget."""
import pytest
from scripts.improvement_sampling_eval import vendor_body
from scripts.answer_quality_msa import request_body
from product.packrag.config import RuntimeContractError


@pytest.mark.parametrize('length',[1,415,1024])
def test_only_sampling_configuration_changes(length):
    tokens=list(range(length));baseline=request_body(tokens,1024);vendor=vendor_body(tokens)
    changed={k for k in baseline.keys()|vendor.keys() if baseline.get(k)!=vendor.get(k)}
    assert changed=={'samplers','temperature','top_k','repeat_penalty','repeat_last_n'}
    assert vendor['prompt']==tokens and vendor['prompt'] is not tokens
    assert 'penalties' in vendor['samplers'] and 'top_k' in vendor['samplers']
    assert 'grammar' not in vendor
    assert len(tokens)+vendor['n_predict']<=3072


@pytest.mark.parametrize('tokens',[[],list(range(1025))])
def test_invalid_input_never_becomes_a_completion(tokens):
    with pytest.raises(RuntimeContractError):vendor_body(tokens)
