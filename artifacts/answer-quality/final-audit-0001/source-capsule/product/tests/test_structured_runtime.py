"""Integrated verified pack -> retrieval -> phases -> cited output, no model scores."""
import json
from types import SimpleNamespace
import pytest
from product.packrag.generator_api import Generated
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from product.packrag.structured_policy import ONE,TWO
from product.tests.test_m5b_admission import Encoder,fixture_pack
from product.tests.test_structured_answer import signed_structure


class Backend:
    def __init__(self,policy,outputs,callback=None):
        self.generation_policy=policy;self.outputs=iter(outputs);self.prompts=[];self.callback=callback
        self.metadata=dict(model_sha256='f'*64,template_sha256='e'*64)
    def tokenize(self,text,*,add_special):return list(range(max(1,len(text.split()))))
    def render_tokens(self,system,user):return self.tokenize(system+' '+user,add_special=False)
    def generate(self,prompt):
        self.prompts.append(prompt)
        if self.callback:self.callback(self,prompt)
        obj=next(self.outputs)
        return Generated('</think>'+json.dumps(obj,ensure_ascii=False),False,tuple(range(30)),
            dict(emitted_token_count=30,reasoning_token_count=1))


def run(tmp_path,policy,outputs,callback=None,signed=False):
    path,key=signed_structure(tmp_path) if signed else fixture_pack(tmp_path/'original')[:2]
    backend=Backend(policy,outputs,callback)
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack)
        backend.pack=pack;backend.registry=registry
        app=PackRAG(registry,Encoder(),backend,policy,retrieval_policy=AR_RETRIEVAL)
        result=app.answer(Query('حسب المادة 1، هل العطلة مؤدى عنها؟','2021-02-09'))
    return result,backend


GOOD=dict(claims=[dict(part='Q1',text='العطلة السنوية مؤدى عنها',ids=['B1'])],missing=[])
PLAN=dict(selections=[dict(part='Q1',ids=['B1'])],missing=[])


@pytest.mark.parametrize('policy,outputs,phases',[(ONE,[GOOD],['structured-one-v1']),
    (TWO,[PLAN,GOOD],['structured-select-v1','structured-explain-v1']),
    (TWO,[dict(selections=[],missing=['Q1']),GOOD],['structured-select-v1','structured-explain-v1']),
    (TWO,[dict(bad=True),GOOD],['structured-select-v1','structured-explain-v1'])])
def test_real_integrated_path_bounded_calls(tmp_path,policy,outputs,phases):
    result,backend=run(tmp_path,policy,outputs)
    assert result['state']=='ANSWER_ACCEPTED',result
    assert result['citations']==['S1'] and result['sources'][0]['canonical_text']=='المادة 1 العطلة السنوية مؤدى عنها'
    assert [p.generation_policy.profile_id for p in backend.prompts]==phases
    assert backend.generation_policy==policy
    assert result['timings']['generation']['emitted_token_count']==30*len(phases)
    assert all(len(p.tokens)+p.max_new_tokens<=3072 for p in backend.prompts)
    if policy==TWO and not outputs[0].get('selections'):assert result['structured']['selection_fallback']


def test_unknown_answer_reference_rejects_without_third_call(tmp_path):
    result,backend=run(tmp_path,TWO,[PLAN,dict(claims=[dict(part='Q1',text='العطلة مؤدى عنها',ids=['B9'])],missing=[])])
    assert result['state']=='UNKNOWN_OR_INVALID_EVIDENCE_REFERENCE' and len(backend.prompts)==2
    assert result['answer'] is None and not result['sources']


def test_backend_identity_changed_during_call_rejects(tmp_path):
    def callback(backend,prompt):backend.metadata['model_sha256']='0'*64
    result,backend=run(tmp_path,ONE,[GOOD],callback)
    assert result['state']=='GENERATOR_IDENTITY_CHANGED' and result['answer'] is None


def test_root_policy_changed_during_selection_rejects_before_explanation(tmp_path):
    def callback(backend,prompt):backend.generation_policy=ONE
    result,backend=run(tmp_path,TWO,[PLAN,GOOD],callback)
    assert result['state']=='RUNTIME_PROFILE_CHANGED' and len(backend.prompts)==1


def test_live_source_mutation_during_generation_fails_closed(tmp_path):
    def callback(backend,prompt):
        backend.pack.by_id['one']['canonical_text']='مصدر مختلف'
    result,backend=run(tmp_path,ONE,[GOOD],callback)
    assert result['state']=='EVIDENCE_CHANGED' and result['answer'] is None and not result['sources']


def test_truncated_explanation_cannot_be_accepted(tmp_path,monkeypatch):
    original=Backend.generate
    def generate(self,prompt):
        from dataclasses import replace
        return replace(original(self,prompt),truncated=prompt.generation_policy.phase=='explain')
    monkeypatch.setattr(Backend,'generate',generate)
    result,backend=run(tmp_path,TWO,[PLAN,GOOD])
    assert result['state']=='GENERATION_UNUSABLE' and len(backend.prompts)==2
    assert result['answer'] is None and result['structured']['phases'][-1]['truncated']


def test_signed_cross_chunk_companion_missing_fails_before_generation(tmp_path):
    result,backend=run(tmp_path,ONE,[GOOD],signed=True)
    assert result['state']=='REQUIRED_COMPANION_NOT_ADMITTED_OR_SELECTED'
    assert backend.prompts==[]


def test_native_dispatch_phase_budgets_without_mutable_root(monkeypatch):
    from product.packrag.generator import LlamaBackend
    from product.packrag.config import RuntimeContractError
    import threading
    backend=object.__new__(LlamaBackend);backend.generation_policy=TWO;backend._mutex=threading.Lock()
    bodies=[]
    backend.tokenize=lambda text,add_special:[99]
    def request(endpoint,body):
        bodies.append(body)
        return dict(tokens=[99,2],content='</think>{}',stop_type='eos',timings={})
    backend.request=request
    from product.packrag.structured_policy import SELECT,EXPLAIN
    from product.packrag.structured_output import question_parts
    from product.tests.test_structured_answer import bundle
    for policy in (SELECT,EXPLAIN):
        prompt=SimpleNamespace(tokens=(1,2),max_new_tokens=policy.generated,generation_policy=policy,
            parts=question_parts('هل الراحة مدفوعة؟'),bundles=(bundle(),))
        out=backend.generate(prompt)
        assert out.timings['emitted_token_count']==2
    assert [b['n_predict'] for b in bodies]==[384,1152]
    assert [b['reasoning_budget_tokens'] for b in bodies]==[128,256]
    assert all(b['grammar_lazy'] and b['generation_prompt']=='<think>' for b in bodies)
    assert backend.generation_policy==TWO
    prompt.generation_policy=ONE
    with pytest.raises(RuntimeContractError):backend.generate(prompt)
