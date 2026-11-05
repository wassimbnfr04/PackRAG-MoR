import json
from pathlib import Path
root = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (root/'records.jsonl').read_text(encoding='utf8').splitlines()]
lines = ['# Evidence and reasoning budget experiment','',
         'Two seen compound questions from the frozen French development set. The host used pinned LFM2.5, Granite and automatic retrieval. For each evidence set, the reasoning cap was the only changed request field. The total generation cap was 1,536 and the server context was 6,144. The harness bypassed admission and used retrieval rank order. Top four had a 1,536 prefill and 1,200 evidence ceiling. Top six had a 2,560 prefill and 2,100 evidence ceiling. All prompt lengths include the template and instructions. The reasoning count includes the closing token. Final counts include the terminal token when returned by the runtime.','',
         '| Case | Chunks | Prompt / evidence | Required articles present | Reasoning cap | Actual reasoning / emitted | Validator | Host model seconds |',
         '| --- | ---: | ---: | --- | ---: | ---: | --- | ---: |']
for r in rows:
    covered = sorted(set(r['required']) & set(r['articles']))
    seconds = (r['timings']['prompt_ms']+r['timings']['predicted_ms'])/1000
    lines.append(f'| {r["case"]} | {r["k"]} | {r["prefill"]} / {r["evidence"]} | {covered} | {r["reasoning_cap"]} | {r["reasoning"]} / {r["emitted"]} | {r["state"]} | {seconds:.1f} |')
for r in rows:
    if r['reasoning_cap']==256:
        lines += ['',f'## {r["case"]} with {r["k"]} chunks','',r['question'],'',f'Required articles {r["required"]}. Retrieved articles {r["articles"]}.','']
        for i,s in enumerate(r['sources'],1):
            lines += [f'**S{i}**',s,'']
    lines += ['',f'### Reasoning cap {r["reasoning_cap"]}', '',
              f'{r["state"]} / {r["reason"]}', '', '```text', r['final'] or '[No final]', '```']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
