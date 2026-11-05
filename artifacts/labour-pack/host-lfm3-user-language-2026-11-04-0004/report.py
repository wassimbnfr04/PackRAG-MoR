import json
from pathlib import Path
run=Path(__file__).resolve().parent
def load(directory):
    return {r['case']:r for r in map(json.loads,(directory/'records.jsonl').read_text(encoding='utf8').splitlines())}
new=load(run)
old=load(run.parent/'host-user-language-prompt-2026-11-04-0001')
assert set(new)==set(old)
lines=['# LFM3 user-language prompt comparison','',
       'The four questions and retrieved evidence texts match the LFM2.5 benchmark exactly. Both use the revised user-language prompt, greedy sampling and a total budget of 1,536 tokens. The LFM3 test uses its own official template and pinned b11960 runtime. The host obtains up to 512 reasoning tokens, inserts the reasoning closer and runs the same final grammar in a continuation call. The reported LFM3 partition includes that supplied closer. This is a comparison of the tested configurations. It does not isolate the model weights from the runtime, template or continuation method.','',
       'Run 0001 reached the output limit on all four prompts without ending reasoning. The raw endpoint did not arm the cap with the prefilled opener. Run 0002 attempted the LFM2.5 server binary and exited before health. Run 0003 passed the zero-budget opener probe but did not reproduce the expected opener on the first real question. These attempts are excluded from quality scoring.','',
       '| Case | LFM2.5 validator and tokens | LFM3 validator and tokens |','| --- | --- | --- |']
for key,r in new.items():
    b=old[key]
    assert r['question']==b['question'] and r['sources']==b['sources']
    lines.append(f'| {key} | {b["state"]}, {b["emitted"]} | {r["state"]}, {r["emitted"]} |')
for key,r in new.items():
    lines += ['',f'## {key}','',r['question'],'',f'Articles {r["articles"]}. Required {r["required"]}.']
    for i,s in enumerate(r['sources'],1):lines += ['',f'**S{i}**',s]
    for label,b in [('LFM2.5',old[key]),('LFM3',r)]:
        lines += ['',f'### {label}','',f'{b["state"]}. Reason {b["reason"]}. Reasoning partition {b["reasoning"]}. Total {b["emitted"]}.','',
                  '```text',b['final'] or '[No final]', '```']
(run/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
