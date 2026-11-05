import json
from pathlib import Path

root = Path(__file__).resolve().parent
def load(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]
baseline = load(root.parent/'host-user-language-prompt-2026-11-04-0001/records.jsonl')
replay = load(root/'1024/records.jsonl')
natural = load(root/'natural/records.jsonl')
review = json.loads((root/'manual-review.json').read_text(encoding='utf8'))
assert len(baseline) == len(replay) == 4
lines = ['# Reasoning headroom and manual source review','',
         'Four frozen prompts using the same model, question, retrieved passages, grammar and greedy sampler. The 512 baseline is reused. The 1,024 replay keeps the 1,536 total output ceiling. For failed cases the natural arm removes the separate reasoning cap and allows up to 12,288 emitted tokens in a 16,384-token host context. The two new runs verified identical prompt token hashes within each case. Timings describe host inference.','',
         'The reasoning count includes the closing token. The final partition includes the terminal token when returned. When the model does not close reasoning, the result has no final partition. The report records counts and final text only.','',
         '| Case | Reasoning cap | Reasoning partition | Final partition | Total emitted | End | Validator | Model seconds |',
         '| --- | --- | ---: | ---: | ---: | --- | --- | ---: |']
for r in baseline+replay+natural:
    reason = r['reasoning']
    final = r['emitted']-reason if reason is not None else 'none'
    count = str(reason) if reason is not None else f'{r["emitted"]} with no close'
    elapsed = (r['timings']['prompt_ms']+r['timings']['predicted_ms'])/1000
    lines.append(f'| {r["case"]} | {r["reasoning_cap"] or "natural"} | {count} | {final} | {r["emitted"]} | {r["stop"]} | {r["state"]} | {elapsed:.1f} |')
for r in baseline:
    case = r['case']
    lines += ['',f'## {case}','',r['question'],'',f'Retrieved articles {r["articles"]}. Required articles {r["required"]}.']
    for i,source in enumerate(r['sources'],1):
        lines += ['',f'**S{i}**',source]
    for t in [r]+[t for t in replay+natural if t['case']==case]:
        arm = str(t['reasoning_cap'] or 'natural')
        lines += ['',f'### {arm}', '', review[f'{case}/{arm}'], '',
                  f'Validator reason {t["reason"] or "none"}.','', '```text', t['final'] or '[No final]', '```']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('\n'.join(lines[:21]))
