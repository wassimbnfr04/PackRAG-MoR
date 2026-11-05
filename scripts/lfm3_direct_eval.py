"""Owner-requested official thinking-off contrast; no model/prompt/source retuning."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time
from product.packrag.config import file_sha,verify_file
from product.packrag.output import validate_final
from product.packrag.plain_policy import nonclaim_label
from product.packrag.quantity_provenance import validate_quantities
from scripts.comparison_host import ComparisonHTTP
from scripts.lfm3_prepare import ROOT,OUT
from scripts.lfm3_eval import check_freeze,request_body,final_record,safe_capture,server

OFF_CASES=('FR12','FR14','NR02','NR04','NR11','NR12','NR14','NR16')
CONTROL_CASES=('FR12','FR14','NR02')


def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def direct_record(response):
    text=response.get('content','').strip();ids=response.get('tokens',[])
    stop=response.get('stop_type');reopened=any(t in text for t in ('<think>','</think>','<|'))
    final=None if reopened else text
    if stop not in ('eos','limit') or any(type(t) is not int for t in ids) or len(ids)>2048:
        raise RuntimeError('Unusable native direct emission')
    echo=response.get('generation_settings',{})
    for key,value in dict(n_predict=2048,temperature=.1,top_k=50,repeat_penalty=1.1,seed=0).items():
        if key not in echo or abs(echo[key]-value)>1e-6:raise RuntimeError('Native setting not echoed: '+key)
    truncated=bool(response.get('truncated')) or stop=='limit'
    return dict(final_only=final,complete=bool(final) and not truncated and not reopened,
        input_truncated=bool(response.get('truncated')),output_truncated=stop=='limit',stop_type=stop,
        malformed_final=reopened,reasoning_reopened=reopened,emitted_tokens=len(ids),
        reasoning_tokens_including_closer=0 if not reopened else None,
        final_and_terminal_tokens=len(ids) if not reopened else None,
        reasoning_mode='official enable_thinking=False; emitted text still requires review for analysis leakage',
        timings=response.get('timings',{}),generation_settings=echo,
        raw_output_sha256=hashlib.sha256(text.encode('utf8')).hexdigest())


@contextmanager
def direct_server(directory):
    pins=json.loads((OUT/'assets-verified.json').read_text(encoding='utf8'))
    binary=Path(pins['binary']);model=Path(pins['model'])
    verify_file(binary,pins['binary_sha256']);verify_file(model,pins['model_sha256'])
    template=OUT/'official-base-files/chat_template.jinja'
    config=json.loads((OUT/'official-base-files/tokenizer_config.json').read_text(encoding='utf8'))
    with socket.socket() as probe:
        probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
    command=[str(binary),'-m',str(model),'-c','3072','-t','8','-tb','8','-ngl','0','-np','1',
        '--host','127.0.0.1','--port',str(port),'--jinja','--chat-template-file',str(template),
        '--reasoning','off','--no-warmup','--perf','--log-disable']
    write(directory/'server-command.json',command)
    write(directory/'identity.json',dict(model_sha256=file_sha(model),binary_sha256=file_sha(binary),
        template_sha256=file_sha(template),enable_thinking=False,source_model_changed=False,
        template_edited=False,context=3072,threads=8,gpu_layers=0))
    with (directory/'server-stdout.txt').open('wb') as stdout,(directory/'server-stderr.txt').open('wb') as stderr:
        process=subprocess.Popen(command,cwd=binary.parent,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            client=ComparisonHTTP(port,template.read_text(encoding='utf8'),config,thinking=False)
            deadline=time.monotonic()+180
            while True:
                if process.poll() is not None:raise RuntimeError('Direct server failed to load')
                try:
                    if client.request('/health').get('status')=='ok':break
                except OSError:pass
                if time.monotonic()>deadline:raise TimeoutError('Direct model load timeout')
                time.sleep(.3)
            yield client
        finally:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=15)
                except subprocess.TimeoutExpired:process.kill();process.wait(timeout=15)


def freeze():
    cases=check_freeze()
    directory=OUT/'thinking-off-freeze-0001';directory.mkdir(exist_ok=False)
    if not (OUT/'lfm3-0002/finished.json').exists():raise RuntimeError('Finish current batch first')
    ledger=[json.loads(s) for s in (OUT/'native-calls.jsonl').read_text().splitlines()]
    if len(ledger)!=13:raise RuntimeError('Unexpected remaining native allocation')
    files=[Path(__file__),ROOT/'product/tests/test_lfm3_direct_diagnostic.py',OUT/'THINKING_OFF_PROTOCOL.md']
    frozen={}
    for path in files:
        target=directory/'source-capsule'/path.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target);frozen[path.relative_to(ROOT).as_posix()]=file_sha(path)
    write(directory/'frozen.json',dict(protected=frozen,parent_freeze_sha256=file_sha(OUT/'freeze-0003/frozen.json'),
        parent_cases_sha256=file_sha(OUT/'freeze-0003/cases.json'),off_cases=OFF_CASES,control_cases=CONTROL_CASES,
        prior_calls=13,maximum_total_calls=24,new_calls=11,thinking_off_before_controls=True,
        owner_authorization='2026-10-28: HOW ABOUT YOU TEST DISABLING THIKING ON LFM3 AND SEE',
        no_new_questions_or_evidence=True,independent_review=False,product_promotion=False))


def run(profile):
    cases=check_freeze()
    frozen=json.loads((OUT/'thinking-off-freeze-0001/frozen.json').read_text(encoding='utf8'))
    if any(file_sha(ROOT/n)!=h for n,h in frozen['protected'].items()):raise RuntimeError('Direct protocol changed')
    if profile=='lfm2-control' and not (OUT/'lfm3-off-0001/finished.json').exists():raise RuntimeError('Test thinking-off first')
    ids=OFF_CASES if profile=='lfm3-off' else CONTROL_CASES
    cases=[next(c for c in cases if c['id']==name) for name in ids]
    directory=OUT/(profile+'-0001');directory.mkdir(exist_ok=False)
    manager=direct_server(directory) if profile=='lfm3-off' else server('lfm2',directory)
    with manager as client:
        closing=client.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens'][0]
        for case in cases:
            check_freeze()
            if any(file_sha(ROOT/n)!=h for n,h in frozen['protected'].items()):raise RuntimeError('Direct protocol changed')
            rendered,tokens=client.render(case['system'],case['user'])
            if profile=='lfm3-off' and not rendered.endswith('<think></think>'):raise RuntimeError('Official thinking-off not applied')
            body=request_body(tokens)
            ledger=OUT/'native-calls.jsonl';prior=[json.loads(s) for s in ledger.read_text().splitlines()]
            if len(prior)>=24 or any(p['model']==profile and p['case']==case['id'] for p in prior):raise RuntimeError('No retries or extra calls')
            with ledger.open('a',encoding='utf8') as stream:
                stream.write(json.dumps(dict(index=len(prior)+1,model=profile,case=case['id'],started_unix=time.time(),
                    prefill=len(tokens),enable_thinking=profile!='lfm3-off',request={k:v for k,v in body.items() if k!='prompt'},
                    prompt_token_sha256=hashlib.sha256(json.dumps(tokens).encode()).hexdigest()))+'\n')
            write(directory/('prompt-identity-'+case['id']+'.json'),dict(system_sha256=hashlib.sha256(case['system'].encode('utf8')).hexdigest(),
                user_sha256=hashlib.sha256(case['user'].encode('utf8')).hexdigest(),rendered_prefix=rendered[-60:],
                enable_thinking=profile!='lfm3-off',official_template_parity=True,source_bundle_changed=False,prefill=len(tokens)))
            start=time.perf_counter();response=client.request('/completion',body)
            if profile=='lfm3-off':
                capture=safe_capture(response,closing)
                if not any(tag in response.get('content','') for tag in ('<think>','</think>','<|')):
                    capture['final_only']=response.get('content','').strip()
                write(directory/('native-final-capture-'+case['id']+'.json'),capture)
                row=direct_record(response)
            else:
                write(directory/('native-final-capture-'+case['id']+'.json'),safe_capture(response,closing))
                row=final_record(response,closing)
            row.update(model=profile,case=case['id'],language=case['language'],question=case['question'],
                prefill_tokens=len(tokens),host_wall_ms=(time.perf_counter()-start)*1000,
                semantic_review='PENDING_SOURCE_REVIEW',phone_performance_measured=False)
            result=validate_final(row['final_only'] or '',{s['id'] for s in case['sources']},truncated=not row['complete'],nonclaim_paragraph=nonclaim_label)
            row['structural']=asdict(result)
            checks=[]
            if row['complete'] and result.state=='ANSWER_ACCEPTED':
                for paragraph in re.split(r'\n\s*\n',row['final_only']):
                    if nonclaim_label(paragraph):continue
                    cited=set(re.findall(r'\[(S[1-9][0-9]*)\]',paragraph))
                    source='\n'.join(s['generator_text'] for s in case['sources'] if s['id'] in cited)
                    reason,items=validate_quantities(paragraph,source,case['question'],language='fr' if case['language']=='fr' else None)
                    checks.append(dict(reason=reason,entries=items))
            row['quantity_checks']=checks
            write(directory/(case['id']+'.json'),row)
            with (directory/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(profile,case['id'],result.state,'complete',row['complete'],'tokens',row['emitted_tokens'],
                'seconds',round(row['host_wall_ms']/1000,2),flush=True)
    write(directory/'finished.json',dict(cases=len(cases),calls=len(cases),quality_review='PENDING',promotion=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('freeze','lfm3-off','lfm2-control'));a=p.parse_args()
    freeze() if a.phase=='freeze' else run(a.phase)
