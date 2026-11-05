"""Higher natural-thinking budgets on host and physical phone, isolated from app."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import socket
import subprocess
import threading
import time
import urllib.request

from product.packrag.config import file_sha,verify_file
from product.packrag.output import validate_final
from product.packrag.plain_policy import nonclaim_label
from scripts.comparison_host import ComparisonHTTP
from scripts.lfm3_prepare import ROOT,OUT as ORIGINAL
from scripts.lfm3_eval import check_freeze,safe_capture
from scripts.lfm3_phone_prepare import OUT,REMOTE,SERIAL,ADB


def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


class BudgetHTTP(ComparisonHTTP):
    def request(self,endpoint,body=None):
        if endpoint not in ('/health','/props','/apply-template','/tokenize','/completion'):
            raise ValueError('Unexpected endpoint')
        data=None if body is None else json.dumps(body,ensure_ascii=False).encode('utf8')
        req=urllib.request.Request(self.url+endpoint,data=data,headers={'Content-Type':'application/json'})
        with self.http.open(req,timeout=1800) as response:return json.load(response)


def body(tokens,cap,context):
    if cap not in (2048,4096,6144) or not 0<len(tokens)<=1024 or len(tokens)+cap>context:
        raise ValueError('Invalid frozen high-budget allocation')
    return dict(prompt=list(tokens),n_predict=cap,stream=False,samplers=['penalties','top_k','temperature'],
        temperature=.1,top_k=50,top_p=1.0,min_p=0.0,repeat_penalty=1.1,repeat_last_n=64,
        presence_penalty=0.0,frequency_penalty=0.0,seed=0,cache_prompt=False,return_tokens=True)


def emission(response,closing,cap):
    row=safe_capture(response,closing);ids=response.get('tokens',[])
    if any(type(t) is not int for t in ids) or len(ids)>cap or response.get('stop_type') not in ('eos','limit'):
        raise RuntimeError('Actual emitted-budget contract failed')
    echo=response.get('generation_settings',{})
    for key,value in dict(n_predict=cap,temperature=.1,top_k=50,repeat_penalty=1.1,seed=0).items():
        if key not in echo or abs(echo[key]-value)>1e-6:raise RuntimeError('Missing/wrong native setting '+key)
    row.update(complete=response['stop_type']=='eos' and not response.get('truncated') and bool(row['final_only']),
        output_truncated=response['stop_type']=='limit',reasoning_cap=None,total_emitted_cap=cap)
    return row


def adb_command(args,timeout=35,check=True):
    result=subprocess.run([str(ADB),'-s',SERIAL,*args],capture_output=True,text=True,encoding='utf8',timeout=timeout)
    if check and result.returncode:raise RuntimeError('ADB failed: '+result.stderr[:200])
    return result


def client_for(port):
    template=(ORIGINAL/'official-base-files/chat_template.jinja').read_text(encoding='utf8')
    config=json.loads((ORIGINAL/'official-base-files/tokenizer_config.json').read_text(encoding='utf8'))
    return BudgetHTTP(port,template,config,thinking=True)


def await_health(client,process,deadline):
    while True:
        if process.poll() is not None:raise RuntimeError('Owned native server exited before health')
        try:
            if client.request('/health').get('status')=='ok':return
        except OSError:pass
        if time.monotonic()>deadline:raise TimeoutError('Native model startup')
        time.sleep(.4)


@contextmanager
def host_server(directory,context):
    pins=json.loads((ORIGINAL/'assets-verified.json').read_text())
    binary=Path(pins['binary']);model=Path(pins['model'])
    verify_file(binary,pins['binary_sha256']);verify_file(model,pins['model_sha256'])
    with socket.socket() as probe:probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
    command=[str(binary),'-m',str(model),'-c',str(context),'-t','8','-tb','8','-ngl','0','-np','1',
        '--host','127.0.0.1','--port',str(port),'--jinja','--chat-template-file',
        str(ORIGINAL/'official-base-files/chat_template.jinja'),'--reasoning','on','--no-warmup','--perf','--log-disable']
    write(directory/'server-command.json',command)
    with (directory/'server-stdout.txt').open('wb') as stdout,(directory/'server-stderr.txt').open('wb') as stderr:
        process=subprocess.Popen(command,cwd=binary.parent,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            client=client_for(port);await_health(client,process,time.monotonic()+180)
            write(directory/'server-props.json',client.request('/props'))
            yield client,None
        finally:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=15)
                except subprocess.TimeoutExpired:process.kill();process.wait(timeout=15)


@contextmanager
def phone_server(directory,context):
    pins=json.loads((OUT/'phone-assets-verified.json').read_text())
    # The official embedded GGUF template is rendered against the independently
    # pinned official Jinja on EVERY question; no altered Android template is used.
    remote_port=random.SystemRandom().randrange(21000,39000)
    port=int(adb_command(['forward','tcp:0',f'tcp:{remote_port}']).stdout.strip())
    command=f'echo $$; export LD_LIBRARY_PATH={REMOTE}; exec {REMOTE}/llama-server -m {pins["remote_model"]} -c {context} -t 4 -tb 4 -ngl 0 -np 1 --host 127.0.0.1 --port {remote_port} --jinja --reasoning on --no-warmup --perf --log-disable'
    write(directory/'server-command.json',dict(adb=[str(ADB),'-s',SERIAL,'shell',command],
        context=context,cpu_threads=4,gpu_layers=0,serial=SERIAL,app_changed=False))
    pid=None
    stdout_path=directory/'server-stdout.txt'
    with stdout_path.open('wb') as stdout,(directory/'server-stderr.txt').open('wb') as stderr:
        process=subprocess.Popen([str(ADB),'-s',SERIAL,'shell',command],stdout=stdout,stderr=stderr,
            creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+180
            while pid is None:
                lines=stdout_path.read_text(encoding='utf8',errors='replace').splitlines()
                if lines and lines[0].strip().isdigit():pid=int(lines[0].strip())
                elif process.poll() is not None:raise RuntimeError('Phone server exited before owned PID')
                elif time.monotonic()>deadline:raise TimeoutError('Phone PID handshake')
                else:time.sleep(.25)
            write(directory/'owned-remote-pid.json',dict(pid=pid,serial=SERIAL,local_forward=port,remote_port=remote_port))
            client=client_for(port);await_health(client,process,deadline)
            props=client.request('/props');write(directory/'server-props.json',props)
            if props.get('model_path')!=pins['remote_model']:raise RuntimeError('Forward reached unexpected model')
            yield client,pid
        finally:
            # Only the exact remote process whose PID this context created.
            if pid is not None:
                identity=adb_command(['shell','cat',f'/proc/{pid}/cmdline'],check=False).stdout
                if pins['remote_model'] in identity and REMOTE+'/llama-server' in identity:
                    adb_command(['shell','kill','-TERM',str(pid)],check=False)
            try:process.wait(timeout=15)
            except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=15)
            adb_command(['forward','--remove',f'tcp:{port}'],check=False)


def telemetry(pid,path,stop):
    while not stop.is_set():
        sample=dict(unix=time.time())
        try:
            status=adb_command(['shell','cat',f'/proc/{pid}/status'],timeout=15).stdout
            mem=adb_command(['shell','cat','/proc/meminfo'],timeout=15).stdout
            for key in ('VmRSS','VmHWM','VmSwap','Threads'):
                match=re.search(r'^'+key+r':\s+(\d+)',status,re.M)
                sample[key]=int(match[1]) if match else None
            for key in ('MemAvailable','MemFree','SwapFree','SwapTotal'):
                match=re.search(r'^'+key+r':\s+(\d+)',mem,re.M)
                sample[key]=int(match[1]) if match else None
        except (OSError,RuntimeError,subprocess.TimeoutExpired) as error:sample['error']=str(error)[:220]
        with path.open('a',encoding='utf8') as stream:stream.write(json.dumps(sample)+'\n')
        stop.wait(5)


def freeze():
    cases=check_freeze();directory=OUT/'freeze-0001';directory.mkdir(exist_ok=False)
    selected=[next(c for c in cases if c['id']==i) for i in ('FR12','NR14')]
    write(directory/'cases.json',selected)
    files=[Path(__file__),ROOT/'scripts/lfm3_phone_prepare.py',ROOT/'product/tests/test_lfm3_budget_diagnostic.py',
        ROOT/'docs/adr/ADR-025-lfm3-higher-budget-phone-probe.md',ORIGINAL/'freeze-0003/cases.json',
        ORIGINAL/'assets-verified.json',OUT/'android-runtime-source.json']
    protected={}
    for path in files:
        name=path.relative_to(ROOT);target=directory/'source-capsule'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target);protected[name.as_posix()]=file_sha(path)
    write(directory/'frozen.json',dict(protected=protected,cases_sha256=file_sha(directory/'cases.json'),
        host_cases=['FR12','NR14'],host_initial_output=4096,host_initial_context=6144,
        host_conditional_output=6144,host_conditional_context=8192,host_maximum_calls=4,
        phone_case='FR12',phone_baseline=dict(output=2048,context=3072),phone_initial_high=dict(output=4096,context=6144),
        phone_maximum_calls=2,thinking=True,separate_reasoning_cap=None,evaluator_context_override=False,
        actual_retriever_context_replayed=True,source_scope_changed=False,app_modified=False))


def load_cases():
    directory=OUT/'freeze-0001';frozen=json.loads((directory/'frozen.json').read_text())
    if file_sha(directory/'cases.json')!=frozen['cases_sha256']:raise RuntimeError('Frozen source bundle changed')
    for name,sha in frozen['protected'].items():
        if file_sha(ROOT/name)!=sha:raise RuntimeError('Frozen high-budget code changed: '+name)
    return json.loads((directory/'cases.json').read_text(encoding='utf8'))


def run(target,case_id,cap):
    case=next(c for c in load_cases() if c['id']==case_id)
    if target=='host' and cap not in (4096,6144):raise ValueError('Invalid host tier')
    if target=='phone' and (case_id!='FR12' or cap not in (2048,4096,6144)):raise ValueError('Invalid phone tier')
    context={2048:3072,4096:6144,6144:8192}[cap]
    if target=='host' and cap==6144:
        prior=json.loads((OUT/f'host-{case_id}-4096-0001/record.json').read_text())
        if not prior['output_truncated']:raise RuntimeError('Conditional tier only after actual output exhaustion')
    directory=OUT/f'{target}-{case_id}-{cap}-0001';directory.mkdir(exist_ok=False)
    ledger=OUT/'native-calls.jsonl'
    prior=[json.loads(s) for s in ledger.read_text().splitlines()] if ledger.exists() else []
    limit=4 if target=='host' else 2
    if sum(r['target']==target for r in prior)>=limit:raise RuntimeError('Higher-budget allocation exhausted')
    manager=host_server(directory,context) if target=='host' else phone_server(directory,context)
    with manager as (client,pid):
        rendered,tokens=client.render(case['system'],case['user']);request=body(tokens,cap,context)
        closing=client.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
        if len(closing)!=1:raise RuntimeError('Unexpected closer token')
        write(directory/'prompt-identity.json',dict(system_sha256=hashlib.sha256(case['system'].encode('utf8')).hexdigest(),
            user_sha256=hashlib.sha256(case['user'].encode('utf8')).hexdigest(),prefill=len(tokens),
            official_template_parity=True,ending=rendered[-40:],actual_retriever_evidence_replayed=True))
        if pid:
            for name,cmd in (('thermal',['dumpsys','thermalservice']),('battery',['dumpsys','battery'])):
                (directory/(name+'-before.txt')).write_text(adb_command(['shell',*cmd],check=False).stdout,encoding='utf8')
        with ledger.open('a',encoding='utf8') as stream:
            stream.write(json.dumps(dict(index=len(prior)+1,target=target,case=case_id,started_unix=time.time(),
                output_cap=cap,context=context,separate_reasoning_cap=None,thinking=True,
                request={k:v for k,v in request.items() if k!='prompt'}))+'\n')
        stop=threading.Event();thread=None
        if pid:
            thread=threading.Thread(target=telemetry,args=(pid,directory/'memory-samples.jsonl',stop),daemon=True);thread.start()
        start=time.perf_counter()
        try:
            response=client.request('/completion',request)
            write(directory/'native-final-capture.json',safe_capture(response,closing[0]))
            row=emission(response,closing[0],cap)
        finally:
            stop.set()
            if thread:thread.join(timeout=20)
        row.update(target=target,case=case_id,question=case['question'],language=case['language'],
            context=context,prefill_tokens=len(tokens),host_observed_wall_ms=(time.perf_counter()-start)*1000,
            app_end_to_end=False,native_generation_only=True,semantic_review='PENDING_SOURCE_REVIEW')
        result=validate_final(row['final_only'] or '',{s['id'] for s in case['sources']},truncated=not row['complete'],nonclaim_paragraph=nonclaim_label)
        row['structural']=asdict(result)
        if pid:
            for name,cmd in (('thermal',['dumpsys','thermalservice']),('battery',['dumpsys','battery'])):
                (directory/(name+'-after.txt')).write_text(adb_command(['shell',*cmd],check=False).stdout,encoding='utf8')
            samples=[json.loads(s) for s in (directory/'memory-samples.jsonl').read_text().splitlines()]
            valid=[s for s in samples if s.get('VmHWM') is not None]
            row['memory']=dict(samples=len(samples),peak_rss_kib=max((s['VmHWM'] for s in valid),default=None),
                min_mem_available_kib=min((s['MemAvailable'] for s in valid if s['MemAvailable'] is not None),default=None),
                peak_process_swap_kib=max((s.get('VmSwap') or 0 for s in valid),default=None))
        write(directory/'record.json',row)
        print(target,case_id,cap,'complete',row['complete'],'tokens',row['emitted_token_count'],
            'reasoning',row['reasoning_partition'],'seconds',round(row['host_observed_wall_ms']/1000,2),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('freeze','host','phone'))
    p.add_argument('--case',choices=('FR12','NR14'));p.add_argument('--cap',type=int,choices=(2048,4096,6144));a=p.parse_args()
    freeze() if a.phase=='freeze' else run(a.phase,a.case,a.cap)
