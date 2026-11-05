import json
from pathlib import Path

run = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (run/'records.jsonl').read_text(encoding='utf8').splitlines()]
assert len(rows) == 4
prior = {r['case']:r for r in map(json.loads,(run.parent/'host-instruction-budget-2026-11-03-0001/records.jsonl').read_text(encoding='utf8').splitlines()) if r['instruction']=='short' and r['reasoning_cap']==512}
lines = ['# User-language prompt smoke test','',
         'The revised prompt asks the model to answer in the language of the question. The source passages remain French. This host experiment used pinned LFM2.5, 512 reasoning tokens, 1,536 output tokens and the existing experimental six-source harness. Granite supplied evidence automatically. For the two paired French questions, the runner checked that the question and evidence texts exactly matched the earlier shorter-instructions baseline. The English and partial questions are new smoke probes without paired baselines.','',
         '| Case | Required articles retrieved | Prompt tokens | Reasoning / total emitted | Validator |','| --- | --- | ---: | ---: | --- |']
for r in rows:
    lines.append(f'| {r["case"]} | {sorted(set(r["required"]) & set(r["articles"]))} | {r["prefill"]} | {r["reasoning"]} / {r["emitted"]} | {r["state"]} |')
lines += ['', '## Exact revised instructions', '', '```text', (run/'instructions.txt').read_text(encoding='utf8').strip(), '```']
for r in rows:
    lines += ['',f'## {r["case"]}','',r['question'],'',f'Required articles {r["required"]}. Actual articles {r["articles"]}.']
    for i,s in enumerate(r['sources'],1):
        lines += ['', f'**S{i}**',s]
    if r['case'] in prior:
        baseline=prior[r['case']]
        lines += ['', '### Previous shorter prompt', '', f'{baseline["state"]}. {baseline["reason"]}.', '', '```text', baseline['final'], '```']
    lines += ['', '### Revised prompt', '', f'{r["state"]}. {r["reason"]}.', '', '```text', r['final'] or '[No final]', '```']
(run/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

