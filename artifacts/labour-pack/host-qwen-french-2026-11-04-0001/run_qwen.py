import inspect
import json
import time
from pathlib import Path
from unittest.mock import patch

from product.packrag import grounded_policy
from product.packrag.grounded_validation import validate_grounded
from scripts import comparison_host

root = Path.cwd()
out = Path(__file__).resolve().parent
run = out/'qwen'
run.mkdir(exist_ok=False)
source = root/'artifacts/improvements/generator-comparison-2026-10-27-0001/model-source.json'
namespace = dict(vars(grounded_policy))
for function in (grounded_policy.grounded_units,grounded_policy.grounded_grammar):
    code = inspect.getsource(function).replace('len(texts) <= 4','len(texts) <= 6')
    code = code.replace('len(sources) > 4','len(sources) > 6')
    code = code.replace('range(1,len(sources)+1)','range(1,min(4,len(sources))+1)')
    exec(code,namespace)
spawn = comparison_host.subprocess.Popen
def start(argv,**kwargs):
    argv = list(argv)
    argv[argv.index('-c')+1] = '6144'
    (run/'actual-server-command.json').write_text(json.dumps(argv),encoding='utf8')
    return spawn(argv,**kwargs)
prompts = [json.loads(line) for line in (out/'frozen-prompts.jsonl').read_text(encoding='utf8').splitlines()]
assert len(prompts)==6 and len({r['case'] for r in prompts})==6
with patch('scripts.comparison_host.subprocess.Popen',start), comparison_host.comparison_server(root,root.parent,run,source,thinking=False) as (client,metadata), (run/'records.jsonl').open('x',encoding='utf8') as records:
    for r in prompts:
        rendered,tokens = client.render(r['system'],r['user'])
        units = namespace['grounded_units'](r['sources'])
        grammar = namespace['grounded_grammar'](units)
        prefix = 'root ::= "</think>" pad '
        assert grammar.startswith(prefix)
        grammar = 'root ::= pad '+grammar.removeprefix(prefix)
        assert 0<len(tokens)<6144-1536
        start_time = time.perf_counter()
        emission = client.request('/completion',dict(prompt=tokens,n_predict=1536,temperature=0,
            samplers=['temperature'],top_p=1,repeat_penalty=1,seed=0,cache_prompt=False,stream=False,
            return_tokens=True,grammar=grammar))
        elapsed = time.perf_counter()-start_time
        ids = emission['tokens']
        assert len(ids)<=1536
        final = emission['content']
        truncated = emission['truncated'] or emission['stop_type']=='limit'
        verdict = validate_grounded('</think>'+final,units,r['question'],truncated=truncated)
        records.write(json.dumps(dict(case=r['case'],prefill=len(tokens),reasoning=0,emitted=len(ids),
            final=final,state=verdict.state,reason=verdict.reason,stop=emission['stop_type'],
            timings=emission['timings'],host_seconds=elapsed),ensure_ascii=False)+'\n')
        records.flush()
        print(r['case'],verdict.state,len(ids),flush=True)
