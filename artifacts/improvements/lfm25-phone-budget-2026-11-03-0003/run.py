import json, re, subprocess, threading, time
from pathlib import Path
from scripts.lfm3_budget_eval import adb_command, await_health, client_for, telemetry
from scripts.lfm3_phone_prepare import ADB, SERIAL, REMOTE

out = Path(__file__).resolve().parent
model = '/data/local/tmp/packrag-lfm25-26b/model.gguf'
def thermal():
    return int(re.search(r'Thermal Status:\s*(\d+)',adb_command(['shell','dumpsys','thermalservice']).stdout)[1])

for context in (10016,):
    before = thermal()
    print('Initial thermal status',before,flush=True)
    deadline = time.monotonic() + 300
    while before >= 2 and time.monotonic() < deadline:
        time.sleep(15)
        before = thermal()
    if before >= 2:
        print('Stopped before tier due to thermal status',context,before,flush=True)
        break
    print('Starting 9,872 input + 128 output tokens at thermal status',before,flush=True)
    tier = out / str(context)
    tier.mkdir()
    device_port = 27833
    port=int(adb_command(['forward','tcp:0',f'tcp:{device_port}']).stdout.strip())
    command=(f'echo $$; export LD_LIBRARY_PATH={REMOTE}; exec {REMOTE}/llama-server '
             f'-m {model} -c {context} -t 4 -tb 4 -ngl 0 --device none -np 1 '
             f'--host 127.0.0.1 --port {device_port} --no-warmup --perf --no-context-shift')
    (tier/'command.txt').write_text(command,encoding='utf8')
    row=dict(context=context,target_total=10000,thermal_before=before)
    pid=None
    try:
        with (tier/'stdout.txt').open('wb') as stdout,(tier/'stderr.txt').open('wb') as stderr:
            proc=subprocess.Popen([str(ADB),'-s',SERIAL,'shell',command],stdout=stdout,stderr=stderr)
            try:
                deadline=time.monotonic()+150
                while pid is None:
                    lines=(tier/'stdout.txt').read_text(encoding='utf8',errors='replace').splitlines()
                    if lines and lines[0].strip().isdigit():
                        pid=int(lines[0].strip())
                    elif proc.poll() is not None or time.monotonic()>deadline:
                        raise RuntimeError('Phone server startup failed')
                    else:
                        time.sleep(.25)
                client=client_for(port)
                await_health(client,proc,deadline)
                props=client.request('/props')
                assert props.get('model_path')==model
                (tier/'props.json').write_text(json.dumps(props),encoding='utf8')
                text=(' Archive note: verify the reference, record the evidence, and compare each section carefully.\n'*context)
                tokens=client.request('/tokenize',dict(content=text,add_special=True))['tokens'][:context-144]
                assert len(tokens)==context-144
                stop=threading.Event()
                thread=threading.Thread(target=telemetry,args=(pid,tier/'memory.jsonl',stop),daemon=True)
                thread.start()
                start=time.monotonic()
                try:
                    result=client.request('/completion',dict(prompt=tokens,n_predict=128,ignore_eos=True,
                        temperature=0,cache_prompt=False,return_tokens=True,stream=False))
                finally:
                    stop.set()
                    thread.join(20)
                row.update(prefill=len(tokens),emitted=len(result.get('tokens',[])),
                    wall_seconds=time.monotonic()-start,timings=result.get('timings'),
                    truncated=result.get('truncated'),stop=result.get('stop_type'),thermal_after=thermal())
                row['passed']=row['emitted']==128 and not row['truncated'] and row['timings']['prompt_n']==len(tokens)
            finally:
                if pid is not None:
                    identity=adb_command(['shell','cat',f'/proc/{pid}/cmdline'],check=False).stdout
                    if model in identity and f'--port\x00{device_port}' in identity:
                        adb_command(['shell','kill','-TERM',str(pid)],check=False)
                try:
                    proc.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=10)
    except Exception as exc:
        row.update(passed=False,error=repr(exc))
    finally:
        adb_command(['forward','--remove',f'tcp:{port}'],check=False)
    (tier/'result.json').write_text(json.dumps(row,indent=2),encoding='utf8')
    print(json.dumps(row),flush=True)
    if not row['passed'] or row['thermal_after']>=3:
        break


