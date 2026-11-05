"""Revalidate actual saved final/source pairs. No generation or context injection."""
import argparse
import json
from pathlib import Path
import shutil
from types import SimpleNamespace
from product.packrag.config import file_sha
from product.packrag.plain_policy import PLAIN_FR_V2,validate_plain_final


def run(output):
    root=Path(__file__).resolve().parents[1];base=root/'artifacts/improvements/french-integrated-2026-10-27-0001'
    runs=('smoke-0001','smoke-focused-0001','pilot-focused-FR01-0001','pilot-focused-FR12-0001','pilot-focused-FR14-0001')
    paths=[base/name/'records.jsonl' for name in runs]+[Path(__file__),root/'product/packrag/plain_policy.py',
        root/'product/packrag/output.py',root/'product/packrag/quantity_provenance.py',root/'product/packrag/lang/fr_quantity.py']
    protected={path.relative_to(root).as_posix():file_sha(path) for path in paths}
    output.mkdir(parents=True,exist_ok=False)
    for path in paths:
        if path.suffix=='.py':
            target=output/'source-capsule'/path.relative_to(root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
    (output/'frozen.json').write_text(json.dumps(dict(protected=protected,validation_profile=PLAIN_FR_V2.profile_id,
        scope='Saved actual finals and PackRAG-selected evidence only; not new model results',native_calls=0,
        no_generated_claim_rewriting=True),indent=2)+'\n',encoding='utf8')
    results=[]
    for name in runs:
        row=json.loads((base/name/'records.jsonl').read_text(encoding='utf8'));original=row['runtime_result'];emission=original['timings']['generation']
        final=row['final_only'];evidence=[SimpleNamespace(text=e['generator_text']) for e in row['actual_selected_evidence']]
        verified_boundary=final is not None and emission['stop_type']=='eos' and not emission['output_truncated'] and isinstance(emission['reasoning_token_count'],int)
        result=validate_plain_final(final or '',evidence,row['question'],truncated=not verified_boundary,policy=PLAIN_FR_V2)
        if result.text is not None and result.text!=final:raise ValueError('VALIDATOR_REWROTE_FINAL')
        results.append(dict(run=name,case=row['case'],original_state=original['state'],revalidated_state=result.state,
            revalidated_reason=result.reason,final_unchanged=result.text==final if result.text is not None else None,
            semantic_acceptance='UNCHANGED_MANUAL_SOURCE_REVIEW_REQUIRED',source='Actual selected evidence from that native run'))
    if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise ValueError('HISTORICAL_RECORD_OR_VALIDATOR_CHANGED')
    (output/'results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
    (output/'summary.json').write_text(json.dumps(dict(native_calls=0,records_checked=len(results),historical_outputs_unchanged=True,
        changes=[r for r in results if r['original_state']!=r['revalidated_state']],
        caveat='First broad answer remains structurally accepted but materially wrong; FR12 qualifier omission remains. No semantic fix is claimed.'),indent=2)+'\n',encoding='utf8')
    print(json.dumps([(r['run'],r['original_state'],r['revalidated_state']) for r in results]),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.out.resolve())
