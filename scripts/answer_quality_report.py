"""Exact local answer dossier; blank independent review, separate contract/meaning."""
import argparse
import csv
import json
from pathlib import Path
from product.packrag.config import file_sha
from scripts.answer_quality_eval import BASE,ROOT,ledger,sources


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    records=[];lines=['# Answer-quality development dossier','',
        'Exact local outputs. No answer-string grader, independent legal approval, Android result or production promotion is implied. Private reasoning is omitted.','']
    oldpath=ROOT/'artifacts/m5b/small-product-run-0001/records.jsonl'
    old=[json.loads(line) for line in oldpath.read_text(encoding='utf8').splitlines()]
    for path in sorted(BASE.glob('pilot-*/record.json')):
        row=json.loads(path.read_text(encoding='utf8'));result=row['result'];d=result.get('structured',{})
        review=path.parent/'assistant-review.json'
        r=json.loads(review.read_text(encoding='utf8')) if review.exists() else None
        phases=d.get('phases',[])
        counts=[x['timings'] for x in phases]
        summary=dict(run=path.parent.relative_to(ROOT).as_posix(),case=row['case'],candidate=row['candidate'],
            question=row['question'],contract_state=result['state'],assistant_review=r,
            calls=len(phases),reasoning_tokens=sum(t.get('reasoning_token_count') or 0 for t in counts),
            emitted_tokens=sum(t.get('emitted_token_count') or 0 for t in counts),
            generation_host_ms=sum(t.get('host_generation_wall_ms') or 0 for t in counts),
            integrated_host_ms=result['timings'].get('end_to_end_ms'),
            annotation_fallback=d.get('annotation_fallback'),selection_fallback=d.get('selection_fallback'),
            final_only=row.get('final_only'),independent_review='PENDING')
        records.append(summary)
        lines += ['## '+row['candidate']+' / '+row['case'],'',row['question'],'',
            'Contract: '+result['state']+'. Assistant review: '+(r.get('correctness','PENDING') if r else 'PENDING')+'.','',
            'Calls '+str(summary['calls'])+'; actual reasoning '+str(summary['reasoning_tokens'])+'; actual total '+str(summary['emitted_tokens'])+' tokens; summed host generation '+str(round(summary['generation_host_ms'],1))+' ms.','',
            '### Application answer','',result.get('answer') or '[No accepted answer]','']
        for i,phase in enumerate(phases,1):
            lines += ['### Phase '+str(i)+' / '+phase['profile'],'','```json',phase.get('final_only') or '[No completed final]','```','']
        lines += ['### Selected canonical evidence','']
        for e in result.get('selected',[]):lines += [e['id']+' / '+e['chunk_id'],'',e['canonical_text'],'']
        baselines=[b for b in old if b['case']==row['case'] and b['track']=='grounded-answer-v2']
        for b in baselines:
            lines += ['### Saved historical baseline (unchanged)','',
                'Original contract: '+b['state']+'; later parser replay states are separate historical artifacts.','',
                '```text',b.get('final_only') or '[No completed final]','```','']
        if r:lines += ['### Assistant source-based assessment','',json.dumps(r,ensure_ascii=False,indent=2),'']
    (out/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    with (out/'independent-review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        fields=['run','case','candidate','question','contract_state','final_only','correctness','completeness','citation_support','reviewer','notes']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for row in records:w.writerow({k:row[k] for k in fields if k in row})
    summary=dict(status='DEVELOPMENT_REVIEW_DOSSIER_NOT_PROMOTION',records=records,
        actual_native_requests=len(ledger()),maximum_planned_native_requests=38,
        baseline_records_sha256=file_sha(oldpath),current_sources=sources(),
        independent_review=False,android_tested=False,phone_latency_inferred=False)
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(len(records),'records;',len(ledger()),'native requests; independent review blank')


if __name__=='__main__':main()
