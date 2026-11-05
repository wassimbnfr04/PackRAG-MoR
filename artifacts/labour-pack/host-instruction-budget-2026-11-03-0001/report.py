import json
from pathlib import Path
p=Path(__file__).resolve().parent
rows=[json.loads(line) for line in (p/'records.jsonl').read_text(encoding='utf8').splitlines()]
assert len(rows)==8
lines=['# Instruction and reasoning comparison','',
'Two development cases with complete required article coverage. Each case used the same six automatically retrieved chunks in all four conditions. The experiment used the pinned LFM2.5 host runtime, a 6,144-token server context and a 1,536-token generation cap. The host harness extended the four-source grammar to six sources. The existing grammar and validator were shared by both instruction variants. The shorter instruction also explicitly requested French, so the test compares the whole wording change.','',
'| Case | Instructions | Reasoning cap | Prompt tokens | Reasoning used | Total emitted | Validator | Host model seconds |',
'| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |']
for r in rows:
    t=(r['timings']['prompt_ms']+r['timings']['predicted_ms'])/1000
    lines.append(f'| {r["case"]} | {r["instruction"]} | {r["reasoning_cap"]} | {r["prefill"]} | {r["reasoning"]} | {r["emitted"]} | {r["state"]} | {t:.1f} |')
lines += ['', '## Shorter instructions','',json.loads((p/'instructions.json').read_text(encoding='utf8'))['short']]
for r in rows:
    if r['instruction']=='current' and r['reasoning_cap']==512:
        lines += ['',f'## {r["case"]}','',r['question'],'',f'Articles {r["articles"]}. Required {r["required"]}.']
        for i,s in enumerate(r['sources'],1):
            lines += ['',f'**S{i}**',s]
    lines += ['',f'### {r["instruction"]} / {r["reasoning_cap"]}','',f'{r["state"]}. Validator reason {r["reason"]}.','',
              '```text',r['final'] or '[No final]','```']
(p/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
