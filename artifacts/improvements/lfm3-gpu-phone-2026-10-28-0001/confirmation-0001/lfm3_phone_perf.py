"""Small CPU/GPU throughput probes. Never persist generated thinking text."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import threading
import time
from product.packrag.config import file_sha
from scripts.lfm3_prepare import ROOT,OUT as ORIGINAL
from scripts.lfm3_phone_prepare import OUT as BUDGET,REMOTE,SERIAL,ADB
from scripts.lfm3_budget_eval import adb_command,client_for,await_health,telemetry

OUT=ROOT/'artifacts/improvements/lfm3-gpu-phone-2026-10-28-0001'
GPU_REMOTE=REMOTE+'-gpu-shared'
CONFIGS={'cpu4':(4,0),'cpu8':(8,0),'gpu4':(4,99),'gpu8':(8,99),'gpu-partial':(4,12)}


def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


@contextmanager
def native_server(directory,threads,layers,verbosity=3):
    pins=json.loads((BUDGET/'phone-assets-verified.json').read_text())
    remote_port=random.SystemRandom().randrange(21000,39000)
    port=int(adb_command(['forward','tcp:0',f'tcp:{remote_port}']).stdout.strip())
    env=f'export LD_LIBRARY_PATH={GPU_REMOTE}:{REMOTE}; ' if layers else f'export LD_LIBRARY_PATH={REMOTE}; '
    if layers:env+=f'export GGML_BACKEND_PATH={GPU_REMOTE}/libggml-vulkan.so; '
    device='Vulkan0' if layers else 'none'
    command=f'echo $$; {env}exec {REMOTE}/llama-server -m {pins["remote_model"]} -c 6144 -t {threads} -tb {threads} -ngl {layers} --device {device} -np 1 --host 127.0.0.1 --port {remote_port} --jinja --reasoning on --no-warmup --perf -lv {verbosity}'
    write(directory/'server-command.json',dict(command=command,threads=threads,gpu_layers_requested=layers,
        context=6144,model_sha256=pins['model_sha256'],gpu_plugin_env=bool(layers)))
    pid=None;stdout_path=directory/'server-stdout.txt'
    with stdout_path.open('wb') as stdout,(directory/'server-stderr.txt').open('wb') as stderr:
        process=subprocess.Popen([str(ADB),'-s',SERIAL,'shell',command],stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+240
            while pid is None:
                lines=stdout_path.read_text(encoding='utf8',errors='replace').splitlines()
                if lines and lines[0].strip().isdigit():pid=int(lines[0].strip())
                elif process.poll() is not None:raise RuntimeError('Native benchmark server exited')
                elif time.monotonic()>deadline:raise TimeoutError('Owned benchmark PID')
                else:time.sleep(.25)
            write(directory/'owned-pid.json',dict(pid=pid,serial=SERIAL,forward_port=port))
            client=client_for(port);await_health(client,process,deadline)
            props=client.request('/props');write(directory/'server-props.json',props)
            if props.get('model_path')!=pins['remote_model']:raise RuntimeError('Unexpected model')
            yield client,pid
        finally:
            if pid is not None:
                identity=adb_command(['shell','cat',f'/proc/{pid}/cmdline'],check=False).stdout
                if pins['remote_model'] in identity and REMOTE+'/llama-server' in identity:
                    adb_command(['shell','kill','-TERM',str(pid)],check=False)
            try:process.wait(timeout=15)
            except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=15)
            adb_command(['forward','--remove',f'tcp:{port}'],check=False)


def run(config,full=False,case_id='FR12',max_thermal_start=1):
    if not full and case_id!='FR12':raise ValueError('Microbench prompts must stay identical')
    thermal=adb_command(['shell','dumpsys','thermalservice']).stdout
    match=re.search(r'Thermal Status:\s*(\d+)',thermal)
    if match is None or int(match[1])>max_thermal_start:
        raise RuntimeError('THERMAL_COOLDOWN_REQUIRED before model load, no completion started')
    directory=OUT/(config+('-full-'+case_id+'-0001' if full else '-micro-0001'))
    directory.mkdir(exist_ok=False)
    (directory/'thermal-before.txt').write_text(thermal,encoding='utf8')
    case=next(c for c in json.loads((ORIGINAL/'freeze-0003/cases.json').read_text(encoding='utf8')) if c['id']==case_id)
    cap=4096 if full else 256;threads,layers=CONFIGS[config]
    ledger=OUT/'native-calls.jsonl'
    prior=[json.loads(s) for s in ledger.read_text().splitlines()] if ledger.exists() else []
    if sum(not r['full'] for r in prior)>=4 and not full:raise RuntimeError('Micro allocation exhausted')
    if full and any(r['full'] for r in prior):raise RuntimeError('Full allocation exhausted')
    write(directory/'frozen.json',dict(harness_sha256=file_sha(Path(__file__)),case=case_id,generated_cap=cap,
        maximum_start_thermal_status=max_thermal_start,actual_start_thermal_status=int(match[1]),
        question_sha256=hashlib.sha256(case['question'].encode('utf8')).hexdigest(),
        system_sha256=hashlib.sha256(case['system'].encode('utf8')).hexdigest(),
        user_sha256=hashlib.sha256(case['user'].encode('utf8')).hexdigest(),
        evidence_from='Original actual retriever-selected frozen bundle',full_answer_test=full,
        short_generation_note='256-token probes intentionally stop mid-reasoning; not answer-quality results'))
    with native_server(directory,threads,layers) as (client,pid):
        _,tokens=client.render(case['system'],case['user'])
        if not 0<len(tokens)<=1024:raise RuntimeError('Unexpected benchmark input')
        request=dict(prompt=tokens,n_predict=cap,stream=False,samplers=['penalties','top_k','temperature'],
            temperature=.1,top_k=50,top_p=1.0,min_p=0.0,repeat_penalty=1.1,repeat_last_n=64,
            presence_penalty=0.0,frequency_penalty=0.0,seed=0,cache_prompt=False,return_tokens=True)
        with ledger.open('a',encoding='utf8') as stream:stream.write(json.dumps(dict(index=len(prior)+1,config=config,
            full=full,started_unix=time.time(),threads=threads,gpu_layers_requested=layers,cap=cap,prefill=len(tokens)))+'\n')
        stop=threading.Event();thread=threading.Thread(target=telemetry,args=(pid,directory/'memory-samples.jsonl',stop),daemon=True)
        thread.start();start=time.perf_counter()
        try:response=client.request('/completion',request)
        finally:stop.set();thread.join(timeout=20)
        ids=response.get('tokens',[])
        if len(ids)>cap or any(type(t) is not int for t in ids) or response.get('stop_type') not in ('eos','limit'):
            raise RuntimeError('Native benchmark emission failed')
        echo=response.get('generation_settings',{})
        for key,value in dict(n_predict=cap,temperature=.1,top_k=50,repeat_penalty=1.1,seed=0).items():
            if key not in echo or abs(echo[key]-value)>1e-6:raise RuntimeError('Sampler echo mismatch')
        samples=[json.loads(s) for s in (directory/'memory-samples.jsonl').read_text().splitlines()]
        valid=[s for s in samples if s.get('VmHWM') is not None]
        after=adb_command(['shell','dumpsys','thermalservice'],check=False).stdout
        (directory/'thermal-after.txt').write_text(after,encoding='utf8')
        row=dict(config=config,kind='FULL_NATIVE_ANSWER' if full else 'THROUGHPUT_MICROBENCH_NO_ANSWER_QUALITY_CLAIM',
            context=6144,threads=threads,gpu_layers_requested=layers,prefill=len(tokens),emitted_tokens=len(ids),
            timings=response.get('timings',{}),generation_settings=echo,host_wall_seconds=time.perf_counter()-start,
            stop_type=response.get('stop_type'),input_truncated=response.get('truncated'),
            output_text_sha256=hashlib.sha256(response.get('content','').encode('utf8')).hexdigest(),
            reasoning_text_persisted=False,peak_rss_kib=max((s['VmHWM'] for s in valid),default=None),
            min_mem_available_kib=min((s['MemAvailable'] for s in valid if s['MemAvailable'] is not None),default=None))
        if full:
            from scripts.lfm3_eval import safe_capture
            closing=client.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
            write(directory/'native-final-capture.json',safe_capture(response,closing[0]))
        write(directory/'record.json',row)
        print(config,row['kind'],'decode tok/s',row['timings'].get('predicted_per_second'),
            'tokens',len(ids),'wall',round(row['host_wall_seconds'],2),flush=True)


def loader_probe():
    directory=OUT/'gpu-loader-only-0001';directory.mkdir(exist_ok=False)
    write(directory/'purpose.json',dict(no_completion_requested=True,verbosity=5,
        purpose='Model-loading offload proof only; no question or generated private reasoning'))
    with native_server(directory,4,99,verbosity=5):pass
    print('Verbose model-loading proof captured; zero completion calls',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('config',choices=tuple(CONFIGS)+('loader-only',));parser.add_argument('--full',action='store_true')
    parser.add_argument('--case',choices=('FR12','NR14'),default='FR12')
    args=parser.parse_args()
    loader_probe() if args.config=='loader-only' else run(args.config,args.full,args.case)
