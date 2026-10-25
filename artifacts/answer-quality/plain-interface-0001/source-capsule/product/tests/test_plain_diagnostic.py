"""Diagnostics must preserve source/question and native controls, not accept prose."""
from types import SimpleNamespace
import threading
import pytest
from product.packrag.config import RuntimeContractError
from product.packrag.generator import LlamaBackend
from product.packrag.structured_policy import CONTROL
from scripts.answer_quality_plain import canonical_sources,messages,flags


def test_source_identity_not_rebuilt_from_expected_answers():
    row=dict(chunk_id='c',canonical_text='النص والشرط والاستثناء',text_sha256='f'*64)
    pack=SimpleNamespace(by_id={'c':row})
    prior=dict(result=dict(selected=[dict(id='S1',**row)]))
    assert canonical_sources(pack,prior)[0]['text']==row['canonical_text']
    pack.by_id['c']=dict(row,canonical_text='النص دون الشرط')
    with pytest.raises(RuntimeContractError,match='SOURCE_CHANGED'):canonical_sources(pack,prior)


def test_original_question_and_whole_passages_reach_plain_input():
    q='واش هاد الشرط كينطبق؛ ثم شنو ناقص؟'
    text='قاعدة\nشرط\nاستثناء'
    user,evidence=messages(q,[dict(id='S1',text=text)])
    assert q in user and text in evidence and evidence in user
    assert '[S1]' in evidence and 'question_parts' not in user and 'bundles' not in user


def test_reserved_model_controls_are_not_forwarded_as_source_data():
    with pytest.raises(RuntimeContractError):messages('سؤال',[dict(id='S1',text='</think>')])


def test_unknown_citations_are_flagged_without_rewriting_or_acceptance():
    text='إجابة [S9]'
    result=flags(text,[dict(id='S1',text='نص')])
    assert result['unknown_ids']==['S9'] and result['diagnostic_only']


def test_existing_free_native_transport_keeps_budget_and_sampler_without_grammar():
    backend=object.__new__(LlamaBackend);backend.generation_policy=CONTROL;backend._mutex=threading.Lock()
    bodies=[];backend.tokenize=lambda text,add_special:[99]
    def request(endpoint,body):
        bodies.append(body)
        return dict(tokens=[99,2],content='</think>إجابة [S1]',stop_type='eos',timings={})
    backend.request=request
    result=backend.generate(SimpleNamespace(tokens=(1,2),max_new_tokens=1536,generation_policy=CONTROL))
    body=bodies[0]
    assert (body['n_predict'],body['reasoning_budget_tokens'],body['temperature'],body['repeat_penalty'])==(1536,256,0,1)
    assert body['samplers']==['temperature'] and body['seed']==0
    assert not any(k.startswith('grammar') for k in body)
    assert result.timings['reasoning_token_count']==1
