import json
from collections import Counter
from pathlib import Path
root=Path(__file__).parent
rows=[json.loads(l) for l in (root/'records.jsonl').read_text(encoding='utf8').splitlines()]
supported=[r for r in rows if r['required']]
multi=[r for r in supported if len(r['required'])>1]
print(len(rows),len(supported),Counter(r['state'] for r in rows))
for group in (supported,multi):
    for key in ('top','selected'):
        print(key,sum(set(r['required'])<=set(r[key]) for r in group),len(group))
for r in rows:
    if r['case'] in {'DEV-049-fr','DEV-051-fr','DEV-053-fr','DEV-055-fr'}:
        print(r['case'],r['top'],r['state'],r.get('reason'),r.get('evidence_tokens'),r.get('prefill_tokens'),r.get('final'))
        for s in r.get('sources',[]):
            print(s)

review = {
'DEV-049-fr': 'The draft gave the correct trial durations and ordinary notice periods. It omitted the serious-misconduct exception for termination during the trial, repeated itself, and attached irrelevant citations. The validator returned quotes only because a supporting quote was missing.',
'DEV-051-fr': 'Article 52 ranked fifth. Abstention avoided the previous misleading eligibility claim, though Article 53 could have supported a partial answer on rates.',
'DEV-053-fr': 'Articles 152 and 161 support the two requested topics. The model abstained despite having both.',
'DEV-055-fr': 'Articles 231 and 232 were outside the top four. The draft confused scheduling and a salary bonus with leave entitlement. The validator returned quotes only.',
}
lines = ['# Direct top-four host test','',
         'The test passed the first four retrieved chunks in rank order. It bypassed admission and the selector in the diagnostic harness. Source checks, prompt limits and output validation still ran. An over-budget prompt skipped generation rather than dropping a chunk. The same pinned LFM2.5 grounded profile and French development pack were used. Only the four matched compound cases ran native generation.','',
         'Complete article coverage improved from 33/58 to 43/58 overall and from 0/8 to 4/8 on multi-article questions. Nine of 62 French probes exceeded the prompt budget. The four native runs returned two quote fallbacks and two abstentions.']
for r in rows:
    if not r['generated']:
        continue
    lines += ['',f'## {r["case"]} / {r["state"]}','',r['question'],'',f'Top four articles {r["top"]}. Required articles {r["required"]}.','',review[r['case']]]
    for i,source in enumerate(r['sources'],1):
        lines += ['',f'**S{i}**',source]
    lines += ['','```text',r['final'],'```']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
