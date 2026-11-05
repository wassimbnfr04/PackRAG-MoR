"""Read-only branch ablation over saved full ranks, with reviewed source labels."""

import json
from pathlib import Path
from hashlib import file_digest


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TRACE=ROOT/'artifacts/labour-pack/retrieval-root-cause-2026-11-04-0001/rank-trace.json'
CASES=ROOT/'artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-prep-0001/questions.jsonl'
LABELS=HERE.parent/'cross-domain-retrieval-2026-11-04-0001/reviewed-labour-labels.json'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream,'sha256').hexdigest()


def main():
    labels=read(LABELS)
    cases={r['id']:r for r in map(json.loads,CASES.read_text(encoding='utf-8-sig').splitlines())}
    records=[]
    for trace in read(TRACE):
        case=cases[trace['case']]
        required=labels[case['id']]
        by_id={row['chunk_id']:row for row in trace['required_chunks']}
        assert all(all(key in by_id for key in group) for group in required),case['id']
        arms={}
        for arm,field in (('sparse','bm25'),('dense','dense'),('hybrid','fused')):
            arms[arm]={}
            for k in (4,6,24):
                found=sum(any(by_id[key][field] and by_id[key][field]['rank']<=k for key in group)
                          for group in required)
                arms[arm][str(k)]=dict(found=found,complete=found==len(required))
        records.append(dict(id=case['id'],language=case['language'],question=case['question'],
                            supported=bool(required),requirements=len(required),arms=arms,
                            ranks=[dict(article=row['article'],chunk_id=row['chunk_id'],
                                        sparse=row['bm25'],dense=row['dense'],fused=row['fused'])
                                   for row in trace['required_chunks']]))
    summary={}
    for language in ('fr','en'):
        cohort=[r for r in records if r['language']==language and r['supported']]
        summary[language]=dict(supported=len(cohort),unsupported=sum(r['language']==language and not r['supported'] for r in records),
            arms={arm:{str(k):dict(complete=sum(r['arms'][arm][str(k)]['complete'] for r in cohort),
                        macro_recall=sum(r['arms'][arm][str(k)]['found']/r['requirements'] for r in cohort)/len(cohort))
                       for k in (4,6,24)} for arm in ('sparse','dense','hybrid')},
            dense6_gains=[r['id'] for r in cohort if r['arms']['dense']['6']['complete'] and not r['arms']['hybrid']['6']['complete']],
            dense6_losses=[r['id'] for r in cohort if r['arms']['hybrid']['6']['complete'] and not r['arms']['dense']['6']['complete']])
    result=dict(method='Saved physical branch ranks, before admission and prompt packing. Pure dense excludes exact-identifier priority.',
                caveat='Only five supported English questions. Development labels and seen queries. Hybrid fused list has a 16-hit cap, so its @24 is a shortlist score.',
                inputs={str(path.relative_to(ROOT)):sha(path) for path in (TRACE,CASES,LABELS,Path(__file__))},
                summary=summary,records=records)
    with (HERE/'saved-rank-audit.json').open('x',encoding='utf8') as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
        stream.write('\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
