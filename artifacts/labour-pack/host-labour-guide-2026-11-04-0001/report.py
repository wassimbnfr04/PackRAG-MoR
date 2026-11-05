import json
from pathlib import Path

p = Path(__file__).resolve().parent
def read(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]
old = read(p.parent/'host-user-language-prompt-2026-11-04-0001/records.jsonl')
new = read(p/'records.jsonl')
baseline = {r['case']:r for r in old+new if r['instruction']!='guided'}
guided = {r['case']:r for r in new if r['instruction']=='guided'}
assert len(new)==8 and len(baseline)==len(guided)==6 and baseline.keys()==guided.keys()
review = json.loads((p/'manual-review.json').read_text(encoding='utf-8-sig'))
lines = ['# Labour Code guide comparison','',
         'Six paired development questions. Four shared-prompt baselines were reused from the prior user-language smoke. The two new question wordings used familiar source provisions and received fresh baselines. Each pair uses the same question, automatically retrieved French passages, model, template, grammar, sampler and token limits. The host uses the experimental six-source grammar. The sole prompt change is the guide appended to the shared user-language system prompt. Each arm uses a reasoning cap of 512 and an output cap of 1,536.','',
         '| Case | Prompt | Input tokens | Reasoning / emitted | Validator | Manual |',
         '| --- | --- | ---: | ---: | --- | --- |']
for case,a in baseline.items():
    b = guided[case]
    assert a['sources']==b['sources'] and a['question']==b['question']
    for arm,r in [('shared',a),('guided',b)]:
        verdict, note = review[case][arm]
        lines.append(f'| {case} | {arm} | {r["prefill"]} | {r["reasoning"]} / {r["emitted"]} | {r["state"]} | {verdict} |')
lines += ['', '## Exact guide', '', '```text', (p/'guide.txt').read_text(encoding='utf8').strip(), '```']
for case,a in baseline.items():
    lines += ['',f'## {case}','',a['question'],'',f'Required articles {a["required"]}. Retrieved articles {a["articles"]}.']
    for i,s in enumerate(a['sources'],1):
        lines += ['',f'**S{i}**',s]
    for arm,r in [('shared',a),('guided',guided[case])]:
        verdict,note=review[case][arm]
        lines += ['',f'### {arm}','',f'Manual verdict {verdict}. {note}', '',f'Validator reason {r["reason"] or "none"}.','',
                  '```text',r['final'] or '[No final]', '```']
(p/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('\n'.join(lines[:19]))
