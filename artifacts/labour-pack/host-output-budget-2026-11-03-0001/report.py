import json
from pathlib import Path
root=Path(__file__).resolve().parent
files=sorted(root.glob('DEV-*.json'))+[root.parent/'host-output-budget-2026-11-03-0002/P07.json']
lines=['# LFM2.5 output budget comparison','',
       'Both arms used the same pinned Windows CPU runtime and a 6,144-token server context. Only the native output cap changed, from 1,536 to 4,096. Within each pair the tokenized prompt, evidence, grammar, reasoning policy and greedy sampler were identical. The French pairs reused the direct top-four retrieval path and 256-token reasoning cap. P07 replayed the older Arabic-source experiment with its original uncapped reasoning policy and confirmed the historical evidence texts matched. The runs overlapped on the host, so wall times are descriptive and do not estimate phone latency.','',
       '| Case | Prompt tokens | 1,536 cap | 4,096 cap |', '| --- | ---: | --- | --- |']
records=[json.loads(p.read_text(encoding='utf8')) for p in files]
assert len(records)==5 and all(len(r['trials'])==2 for r in records)
def cell(t):
    return f'{t["state"]} ({t["timings"]["emitted_token_count"]} tokens)'
for row in records:
    lines.append(f'| {row["case"]} | {row.get("prefill",row.get("prefill_tokens"))} | {cell(row["trials"][0])} | {cell(row["trials"][1])} |')
for row in records:
    lines += ['',f'## {row["case"]}','',row['question'],'','Prompt token hash '+row['prompt_sha256'],'']
    for i,s in enumerate(row['sources'],1):
        lines += [f'**S{i}**',s,'']
    for t in row['trials']:
        lines += [f'### Output cap {t["cap"]}','',t['state']+' / '+str(t['reason']),'',
                  '```text',t['final'] or '[No final text emitted]', '```','']
(root/'RESULTS.md').write_text('\n'.join(lines),encoding='utf8')
