"""Four frozen seen-case samples with vendor settings; no automatic quality acceptance."""
import argparse
import json
from pathlib import Path
import shutil
import time
from product.packrag.config import file_sha
from scripts.answer_quality_msa import request_body, emission
from scripts.answer_quality_plain import flags
from scripts.m5_host_runtime import host_server
from product.packrag.structured_policy import CONTROL

CASES=('F02','F04','F06','F08')


def vendor_body(tokens):
    body=request_body(tokens,1024)
    body.update(samplers=['penalties','top_k','temperature'],temperature=0.1,top_k=50,
        repeat_penalty=1.1,repeat_last_n=64)
    return body


def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')


def run(assets,output):
    root=Path(__file__).resolve().parents[1]
    prior=root/'artifacts/answer-quality/msa-budget-0002'
    frozen=json.loads((prior/'frozen.json').read_text(encoding='utf8'))
    if file_sha(prior/'cases.json')!=frozen['cases_sha256']:raise RuntimeError('Original frozen cases changed')
    all_cases=json.loads((prior/'cases.json').read_text(encoding='utf8'))
    cases=[next(c for c in all_cases if c['id']==name) for name in CASES]
    old=[json.loads(line) for line in (prior/'records.jsonl').read_text(encoding='utf8').splitlines()]
    baseline=[next(r for r in old if r['case']==name and r['reasoning_cap']==1024) for name in CASES]
    output.mkdir(parents=True,exist_ok=False)
    write(output/'cases.json',cases);write(output/'baseline.json',baseline)
    protected={}
    paths=list((root/'product/packrag').rglob('*.py'))+list((root/'product/config').glob('*.json'))
    paths+=[root/'scripts'/name for name in ('improvement_sampling_eval.py','m5_host_runtime.py',
        'answer_quality_msa.py','answer_quality_plain.py')]
    for p in paths:
        relative=p.relative_to(root);target=output/'source-capsule'/relative
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
        protected[relative.as_posix()]=file_sha(p)
    protected[str((prior/'cases.json').relative_to(root))]=file_sha(prior/'cases.json')
    protected[str((prior/'records.jsonl').relative_to(root))]=file_sha(prior/'records.jsonl')
    identity=dict(system=frozen['system'],case_ids=list(CASES),cases_sha256=file_sha(output/'cases.json'),
        model=frozen['model'],sampling={k:v for k,v in vendor_body([1]).items() if k!='prompt'},
        prior_baseline='artifacts/answer-quality/msa-budget-0002',protected=protected,
        native_call_ceiling=4,seen_cases=True,automatic_acceptance=False)
    write(output/'frozen.json',identity)
    def verify():
        if file_sha(output/'cases.json')!=identity['cases_sha256']:raise RuntimeError('Frozen inputs changed')
        if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise RuntimeError('Diagnostic source changed')
    records=[]
    with host_server(assets,output,policy=CONTROL) as backend:
        closing=backend.tokenize('</think>',add_special=False)
        if len(closing)!=1:raise RuntimeError('Closing marker changed')
        for case in cases:
            verify()
            if backend.render_tokens(frozen['system'],case['user_message'])!=case['tokens']:
                raise RuntimeError('Frozen prompt/tokenizer differs')
            body=vendor_body(case['tokens'])
            if len(records)>=4:raise RuntimeError('Native call ceiling reached')
            with (output/'native-calls.jsonl').open('a',encoding='utf8') as stream:
                stream.write(json.dumps(dict(case=case['id'],index=len(records)+1,started_unix=time.time(),
                    request={k:v for k,v in body.items() if k!='prompt'}))+'\n')
            started=time.perf_counter();response=backend.request('/completion',body)
            parsed=emission(response,closing[0],1024)
            settings=response.get('generation_settings',{})
            actual={name:settings.get(name) for name in ('samplers','temperature','top_k','repeat_penalty','repeat_last_n','seed')}
            if actual['samplers']!=body['samplers'] or actual['top_k']!=50 or actual['repeat_last_n']!=64 or actual['seed']!=0:
                raise RuntimeError('Native sampler settings not applied: '+repr(actual))
            if any(not isinstance(actual[k],(int,float)) or abs(actual[k]-body[k])>1e-5 for k in ('temperature','repeat_penalty')):
                raise RuntimeError('Native sampling parameters not applied')
            row=dict(case=case['id'],question=case['question'],sources=case['sources'],
                prefill_tokens=len(case['tokens']),actual_sampling=actual,**parsed,
                host_wall_ms=(time.perf_counter()-started)*1000,automatic_acceptance=False,
                format_flags=flags(parsed['final_only'],case['sources']))
            records.append(row)
            with (output/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(case['id'],parsed['stop_type'],parsed['reasoning_end'],parsed['emitted_token_count'],'tokens',flush=True)
    verify()
    lines=['# Exact vendor-sampling diagnostic answers','',
        'Four seen cases, one sample each. Baseline is the saved 1,024-reasoning cell. No semantic promotion.','']
    for case,new,old in zip(cases,records,baseline,strict=True):
        lines+=['## '+case['id'],'',case['question'],'','### Greedy baseline','',old['final_only'] or '[No final]',
            '','### Vendor sampling final','',new['final_only'] or '[No final]','','### Exact supplied evidence','']
        for s in case['sources']:lines+=['['+s['id']+'] article '+str(s['article']),'',s['text'],'']
    (output/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    write(output/'summary.json',dict(native_calls=len(records),all_settings_verified=True,
        all_eos=all(r['stop_type']=='eos' for r in records),semantic_review='PENDING_SOURCE_BASED_REVIEW',
        promotion=False,seen_development_only=True))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run(a.assets_root.resolve(),a.out.resolve())
