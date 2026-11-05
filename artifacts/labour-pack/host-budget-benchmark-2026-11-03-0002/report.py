import csv,json,statistics
from collections import Counter
from pathlib import Path
p=Path(__file__).resolve().parent
r=[json.loads(s) for s in (p/'records.jsonl').read_text(encoding='utf8').splitlines()]
reviews={(a['case'],int(a['k'])):a for a in csv.DictReader((p/'manual-review.csv').open(encoding='utf-8-sig'))}
assert len(r)==len(reviews)==36 and all((x['case'],x['k']) in reviews for x in r)
hard={x['case'] for x in r if x['k']==6}
lines=['# French Labour Code budget benchmark','',
'24 distinct development questions and 36 host calls. The 12 hard cases were paired. The two partial questions were written for this benchmark and the other questions came from the existing frozen development set. The first harness attempt failed before inference because it lacked the PROFILE import. This completed run used the pinned model and Granite with automatic retrieval in rank order and bypassed production admission. It used a 6,144-token server context. The six-source condition extended the grammar in the harness only. Both configurations used the same maximum of four citations per claim and four quote references per answer. Oversized prompts dropped whole chunks from the end of the ranked list.','',
'The 3,072 output cap was a gated replay for hard cases that exhausted 1,536 in the wider setting. No case hit the gate, so this benchmark compares retrieval and reasoning bundles at a fixed output cap. Those two variables change together in the paired comparison.','',
'| Cohort | Complete article coverage | Auto accepted | Manual pass / qualified / fail | Median prompt | Median emitted | Max emitted | Median inference s |',
'| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |']
for name,group in [('Four chunks and 256 reasoning, all', [x for x in r if x['k']==4]),
 ('Four chunks and 256 reasoning, hard',[x for x in r if x['k']==4 and x['case'] in hard]),
 ('Six chunks and 512 reasoning, hard',[x for x in r if x['k']==6])]:
    supported=[x for x in group if x['required']]
    coverage=sum(set(x['required'])<=set(x['articles']) for x in supported)
    counts=Counter(reviews[x['case'],x['k']]['manual'] for x in group)
    t=[(x['timings']['prompt_ms']+x['timings']['predicted_ms'])/1000 for x in group]
    lines.append(f'| {name} | {coverage}/{len(supported)} | {sum(x["state"]=="ANSWER_ACCEPTED" for x in group)}/{len(group)} | {counts["pass"]} / {counts["qualified"]} / {counts["fail"]} | {statistics.median(x["prefill"] for x in group):g} | {statistics.median(x["emitted"] for x in group):g} | {max(x["emitted"] for x in group)} | {statistics.median(t):.1f} |')
lines += ['', 'Manual pass means correct, complete and usable. Qualified means the main answer or partial-answer behavior was useful but had citation, relevance, presentation or completeness problems. The four manual passes are unsupported questions that correctly abstained.', '']
for x in r:
    a=reviews[x['case'],x['k']]
    lines += [f'## {x["case"]} with up to {x["k"]} chunks','',x['question'],'',
              f'Expected articles {x["required"]}. Actual articles {x["articles"]}. Prompt {x["prefill"]} tokens, evidence {x["evidence"]}, reasoning {x["reasoning"]} including its closing token, emitted {x["emitted"]}.',
              f'Automatic state {x["state"]}. Reason {x["reason"]}. Manual judgment {a["manual"]}. {a["notes"]}','']
    for i,s in enumerate(x['sources'],1):lines += [f'**S{i}**',s,'']
    lines += ['```text',x['final'] or '[No final]','```','']
(p/'RESULTS.md').write_text('\n'.join(lines),encoding='utf8')
assert all(x['stop']=='eos' for x in r)
print('\n'.join(lines[:14]))
