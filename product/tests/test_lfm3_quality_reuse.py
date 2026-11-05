"""A saved answer can be reused only for the identical experimental condition."""
import copy
import hashlib
import pytest
from scripts.lfm3_quality_high_budget import require_reused_compatible


def valid():
    case=dict(id='case',question='question',system='system',user='actual retrieved source message')
    row=dict(case='case',question='question',target='host',context=6144,total_emitted_cap=4096,prefill_tokens=714,
        generation_settings=dict(n_predict=4096,temperature=.1,top_k=50,repeat_penalty=1.1,repeat_last_n=64,
            top_p=1.0,min_p=0.0,presence_penalty=0.0,frequency_penalty=0.0,seed=0,
            samplers=['penalties','top_k','temperature']))
    identity=dict(official_template_parity=True,prefill=714,
        system_sha256=hashlib.sha256(case['system'].encode()).hexdigest(),
        user_sha256=hashlib.sha256(case['user'].encode()).hexdigest())
    return row,identity,case


def test_identical_condition_reuses_metadata_without_inspecting_answer_strings():
    row,identity,case=valid();row['final_only']='Not inspected by protocol compatibility check'
    require_reused_compatible(row,identity,case,714)


@pytest.mark.parametrize('field,value',[('target','phone'),('context',3072),('total_emitted_cap',2048),('question','different')])
def test_wrong_device_budget_or_question_cannot_be_reused(field,value):
    row,identity,case=valid();row[field]=value
    with pytest.raises(RuntimeError):require_reused_compatible(row,identity,case,714)


def test_changed_context_message_or_sampler_cannot_be_reused():
    row,identity,case=valid();changed=copy.deepcopy(identity);changed['user_sha256']='0'*64
    with pytest.raises(RuntimeError,match='prompt'):require_reused_compatible(row,changed,case,714)
    row['generation_settings']['repeat_penalty']=1
    with pytest.raises(RuntimeError,match='sampler'):require_reused_compatible(row,identity,case,714)
