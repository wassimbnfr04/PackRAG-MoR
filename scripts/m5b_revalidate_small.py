"""Replay saved final text through repaired validation, never new inference."""
import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path

from product.packrag.config import file_sha
from product.packrag.grounded_policy import grounded_units
from product.packrag.grounded_v2 import validate,GROUNDED_V2,QUOTES_V2
from scripts.m5b_product_check import evaluation_sources,write


def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--dataset',type=Path,required=True);p.add_argument('--capsule',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    old=json.loads((a.dataset/'FROZEN_INPUTS.json').read_text(encoding='utf8'))
    assert all(file_sha(a.capsule/name)==h for name,h in old['sources'].items()),'OLD_SOURCE_CAPSULE_CHANGED'
    assert file_sha(a.dataset/'dataset.json')==old['dataset_sha256'],'OLD_DATASET_CHANGED'
    old_hash=file_sha(a.run/'records.jsonl');current=evaluation_sources()
    data=json.loads((a.dataset/'dataset.json').read_text(encoding='utf8'));cases={c['id']:c for c in data['cases']}
    records=[json.loads(line) for line in (a.run/'records.jsonl').read_text(encoding='utf8').splitlines()]
    result=[]
    for row in records:
        if row['track']=='model-only':continue
        r=dict(case=row['case'],track=row['track'],original_state=row['state'],original_reason=row.get('reason'),
               revalidated=False,new_model_generation=False)
        if row.get('final_only') is not None:
            units=grounded_units([s['text'] for s in row['selected_evidence']])
            truncated=row.get('result',{}).get('timings',{}).get('generation',{}).get('output_truncated',False)
            output=validate('</think>'+row['final_only'],units,cases[row['case']]['question'],truncated=truncated,
                            policy=QUOTES_V2 if row['track']=='quotes-research-v2' else GROUNDED_V2)
            r.update(revalidated=True,current_state=output.state,current_reason=output.reason,validated_output=asdict(output))
        else:
            r.update(current_state=row['state'],current_reason=row.get('reason'),note='No completed final or no invocation; original state retained, not regenerated')
        result.append(r)
    assert file_sha(a.run/'records.jsonl')==old_hash,'OLD_RECORDS_CHANGED'
    assert current==evaluation_sources(),'CURRENT_SOURCE_CHANGED'
    write(a.out/'records.json',result)
    summary=dict(status='SAVED_FINAL_REVALIDATION_ONLY_NOT_NEW_MODEL_RESULTS',old_records_sha256=old_hash,
        checked_records=len(result),revalidated_finals=sum(r['revalidated'] for r in result),new_generations=0,
        changed=[dict(case=r['case'],track=r['track'],before=r['original_state'],after=r['current_state']) for r in result if r['original_state']!=r['current_state']],
        grounded_states=dict(Counter(r['current_state'] for r in result if r['track']=='grounded-answer-v2')),
        independent_semantic_review=False,current_source_hashes=current,harness_sha256=file_sha(Path(__file__)))
    write(a.out/'summary.json',summary)
    print(json.dumps(dict(states=summary['grounded_states'],changed=summary['changed'],new_generations=0),ensure_ascii=False),flush=True)


if __name__=='__main__':main()
