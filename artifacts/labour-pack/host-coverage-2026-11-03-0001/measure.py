import json
from pathlib import Path

run = Path(__file__).parent
records = [json.loads(line) for line in (run / 'records.jsonl').read_text(encoding='utf8').splitlines()]
for revision in ('v2', 'v3'):
    supported = [r for r in records if r['revision']==revision and r['required_articles']]
    def found(row, kind):
        if kind == 'selected':
            return {int(s['article']) for s in row['selected']}
        return {int(a) for a in row['pool_articles'][:4]}
    for kind in ('pool','selected'):
        recalls = [len(found(r, kind)&set(r['required_articles']))/len(r['required_articles']) for r in supported]
        compound = [set(r['required_articles']) <= found(r, kind) for r in supported if len(r['required_articles']) > 1]
        print(revision,kind,len(supported),round(sum(recalls)/len(recalls)*100,2),sum(x==1 for x in recalls),sum(compound),len(compound))
    print('chunks',max(len(r['selected']) for r in supported))
for r in records:
    if r['generated']:
        print(r['case'],r['state'],r.get('rejection_reason'),[(s['article'],s['canonical_text']) for s in r['selected']],r['final_only'])

manual = {
'DEV-051-fr': 'The rates agree with Article 53, but Article 350 covers a separate seniority bonus and cannot establish dismissal eligibility. Article 52 never reached the model. The answer confused amount with eligibility, omitted six months in the same enterprise, and was automatically accepted.',
'DEV-053-fr': 'Article 161 supports twelve months of access to nursing breaks following return to work. The answer falsely described this as twelve months of maternity leave. Article 152 was absent. The duplicate quotation reference triggered rejection.',
'DEV-055-fr': 'The model correctly abstained on Article 234 alone. That provision addresses the date used to assess service for the supplement, while the requested calculation requires Articles 231 and 232.',
'DEV-049-fr': 'Article 13 supports the two- and eight-day notice periods. The answer omitted the serious-misconduct exception for ending the trial and could not supply the trial durations from Article 14. Duplicate U1 caused rejection.',
}
lines = ['# Host coverage comparison', '',
         '58 supported French probes from the frozen development set. Article-level Recall@4 is averaged per question using the first four physical retrieval hits. Prompt coverage counts the required article IDs in the selected chunks, so a hit on a split article alone does not prove full-span coverage. Cases without native generation used a stub to inspect the actual prepared prompt. Their synthetic output states are excluded from the answer review.', '',
         'V3 adds an opt-in split for coordinated French topic requests. Two focus embeddings rank the existing candidate pool with the whole question contributing 25% of the score. Existing companion closure and the four-chunk and token budgets apply. Real runs use the same pinned LFM2.5 and grounded profile with the 256-token reasoning cap.', '',
         '| Selector | Retrieval Recall@4 | Complete in prompt | Complete on multi-article probes |', '| --- | ---: | ---: | ---: |']
for revision in ('v2','v3'):
    group = [r for r in records if r['revision']==revision and r['required_articles']]
    assert len(group)==58
    recall = sum(len(found(r,'pool') & set(r['required_articles']))/len(r['required_articles']) for r in group)/len(group)
    full = sum(set(r['required_articles']) <= found(r,'selected') for r in group)
    multi = [r for r in group if len(r['required_articles'])>1]
    complete = sum(set(r['required_articles']) <= found(r,'selected') for r in multi)
    lines.append(f'| {revision} | {recall:.2%} | {full}/{len(group)} | {complete}/{len(multi)} |')
for r in records:
    if not r['generated']:
        continue
    lines += ['',f'## {r["case"]} / {r["state"]}', '', r['query']['raw'], '',
              f'Expected evidence articles for review {r["required_articles"]}. Retrieved in order {r["pool_articles"]}.',
              f'Validator reason {r.get("rejection_reason") or "none"}.']
    for source in r['selected']:
        lines += ['', f'**{source["id"]} / Article {source["article"]}**', '', source['canonical_text']]
    lines += ['', '```text', r['final_only'] or '[No final]', '```', '',manual[r['case']]]
(run/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

