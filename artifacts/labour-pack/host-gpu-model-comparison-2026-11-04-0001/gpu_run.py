import argparse
from contextlib import contextmanager
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import time
import urllib.request

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PREP = OUT.with_name('host-gpu-model-comparison-2026-11-04-prep-0001')
ASSETS = json.loads((PREP/'assets.json').read_text(encoding='utf-8-sig'))
MODELS = {m['id']:m for m in ASSETS['models'] if m['id']!='ministral3'}
MODELS['lfm3']['sha256'] = '43a7d09a0e9cba91b63eb7052488b9564569bddfd65754d2e426465e572a7452'
SYSTEM = (PREP/'system-prompt.txt').read_text(encoding='utf-8-sig').strip()
RUNTIME = ROOT/'vendor/comparison/llama-b11960-vulkan/llama-server.exe'
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
SAMPLER = dict(temperature=0,top_p=1,top_k=0,min_p=0,repeat_penalty=1,seed=0,cache_prompt=False)
CONTEXT = 6000

def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()

def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

class Client:
    def __init__(self, port):
        self.url=f'http://127.0.0.1:{port}'
    def request(self, route, body=None, timeout=240):
        payload=json.dumps(body,ensure_ascii=False).encode() if body is not None else None
        req=urllib.request.Request(self.url+route,data=payload,headers={'Content-Type':'application/json'})
        with HTTP.open(req,timeout=timeout) as response:
            return json.load(response)
    def tokens(self, text, special=False):
        return self.request('/tokenize',dict(content=text,add_special=special,parse_special=True))['tokens']

@contextmanager
def server(model, phase):
    artifact = (ROOT/MODELS[model]['file']).resolve()
    if sha(artifact)!=MODELS[model]['sha256']:
        raise RuntimeError(f'{model} checkpoint hash mismatch')
    directory=OUT/phase/model
    directory.mkdir(parents=True,exist_ok=False)
    with socket.socket() as probe:
        probe.bind(('127.0.0.1',0))
        port=probe.getsockname()[1]
    command=[str(RUNTIME),'-m',str(artifact),'-c',str(CONTEXT),'-np','1','-ngl','99',
             '--device','Vulkan1','--fit','off','--host','127.0.0.1','--port',str(port),
             '--jinja','--reasoning','on','--reasoning-format','deepseek',
             '--no-context-shift','--no-warmup','--perf','-lv','4']
    save(directory/'command.json',dict(command=command,binary_sha256=sha(RUNTIME),weights_sha256=MODELS[model]['sha256']))
    with (directory/'stdout.log').open('wb') as stdout,(directory/'stderr.log').open('wb') as stderr:
        proc=subprocess.Popen(command,cwd=RUNTIME.parent,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            client=Client(port)
            deadline=time.monotonic()+150
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f'{model} runtime exited with {proc.returncode}')
                try:
                    if client.request('/health',timeout=3).get('status')=='ok':
                        break
                except OSError as exc:
                    health_error=repr(exc)
                    time.sleep(.25)
            else:
                raise TimeoutError(f'{model} runtime health: {health_error}')
            log=(directory/'stderr.log').read_text(encoding='utf8',errors='replace')
            offload=re.search(r'offloaded (\d+)/(\d+) layers to GPU',log)
            if 'NVIDIA GeForce RTX 4090' not in log or not offload or offload[1]!=offload[2]:
                raise RuntimeError(f'{model} GPU offload was not verified')
            props=client.request('/props')
            save(directory/'props.json',props)
            yield client,directory
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

def preflight(model, phase):
    with server(model,phase) as (client,directory):
        messages=[dict(role='system',content='Answer the arithmetic question briefly.'),
                  dict(role='user',content='What is 139 multiplied by 27?')]
        prompt=client.request('/apply-template',dict(messages=messages))['prompt']
        safe=[]
        for cap in (0,32,128):
            body=dict(SAMPLER,messages=messages,max_tokens=256,reasoning_budget_tokens=cap,
                      reasoning_budget_message='',return_tokens=True)
            result=client.request('/v1/chat/completions',body)
            choice=result['choices'][0]
            message=choice['message']
            reasoning=message.get('reasoning_content') or ''
            timing=result.get('timings',{})
            row=dict(cap=cap,prompt_tail=prompt[-90:],prompt_tokens_estimate=len(client.tokens(prompt,True)),
                     reason_retokenized=len(client.tokens(reasoning)) if reasoning else 0,
                     final=message.get('content'),usage=result.get('usage'),finish=choice['finish_reason'],
                     timings=timing,response_keys=list(result),choice_keys=list(choice),message_keys=list(message))
            safe.append(row)
            print(model,cap,row['reason_retokenized'],row['finish'],row['usage'],flush=True)
        save(directory/'probe.json',safe)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('model',choices=MODELS)
    parser.add_argument('--phase',default='preflight-0003')
    args=parser.parse_args()
    preflight(args.model,args.phase)

