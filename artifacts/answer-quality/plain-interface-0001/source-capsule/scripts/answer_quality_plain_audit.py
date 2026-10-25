"""Persist the completed four-call diagnostic's actual preservation/budget audit."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
from product.packrag.config import LOCK,file_sha
from scripts.answer_quality_plain import ROOT,BASE,CASES,verify,write


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    directory=a.out.resolve()
    if (directory/'FINAL_AUDIT.json').exists():raise RuntimeError('NO_AUDIT_OVERWRITE')
    frozen,cases=verify(directory)
    rows=[json.loads(x) for x in (directory/'records.jsonl').read_text(encoding='utf8').splitlines()]
    calls=[json.loads(x) for x in (directory/'native-calls.jsonl').read_text(encoding='utf8').splitlines()]
    emissions=[json.loads(x) for x in (directory/'native-emissions.jsonl').read_text(encoding='utf8').splitlines()]
    assert tuple(r['case'] for r in rows)==CASES
    assert len(calls)==len(emissions)==4
    for case,row,call,emission in zip(cases,rows,calls,emissions,strict=True):
        assert case['id']==row['case']==call['case']==emission['case']
        assert case['question']==row['question'] and case['sources']==row['sources']
        assert not row['automatic_acceptance'] and not row['truncated']
        assert row['final_only']==emission['final_only']
        assert emission['stop_type']=='eos' and not emission['input_truncated']
        assert 0<emission['emitted_token_count']<=1536
        assert 0<emission['reasoning_partition']<=260
        assert emission['emitted_token_count']==row['timings']['emitted_token_count']
        assert (call['n_predict'],call['reasoning_budget_tokens'],call['temperature'],call['repeat_penalty'],call['seed'])==(1536,256,0,1,0)
        assert call['samplers']==['temperature'] and not any(k.startswith('grammar') for k in call)
        assert row['prefill_tokens']<=1536 and row['evidence_tokens']<=1200
        assert row['generator']['model_sha256']==LOCK['generator']['sha256']
        assert row['generator']['template_sha256']==LOCK['generator']['chat_template_sha256']
    assert [c['combined_call_index'] for c in calls]==[13,14,15,16]
    suite=ET.parse(BASE/'plain-regression-0001/junit.xml').getroot().find('testsuite')
    assert [int(suite.attrib[k]) for k in ('tests','failures','errors','skipped')]==[1385,0,0,0]
    with (directory/'independent-review.csv').open(encoding='utf-8-sig') as f:reviews=list(csv.DictReader(f))
    assert len(reviews)==4 and all(not r[k] for r in reviews for k in ('correctness','completeness','citation_support','reviewer','notes'))
    paths=[ROOT/'scripts/answer_quality_plain.py',Path(__file__),ROOT/'product/tests/test_plain_diagnostic.py',ROOT/'docs/m5/PLAIN_INTERFACE_DIAGNOSTIC_RESULTS.md']
    capsule={}
    for path in paths:
        name=path.relative_to(ROOT).as_posix();target=directory/'source-capsule'/name
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
        capsule[name]=file_sha(path);assert file_sha(target)==capsule[name]
    evidence={n:file_sha(directory/n) for n in ('frozen.json','cases.json','records.jsonl','native-calls.jsonl','native-emissions.jsonl',
        'measurement-summary.json','ANSWERS_FOR_REVIEW.md','assistant-review.json','independent-review.csv')}
    write(directory/'FINAL_AUDIT.json',dict(status='FOUR_DIAGNOSTIC_CALLS_COMPLETE_NO_PROMOTION',
        protected_historical_product_config_android_owner_files_unchanged=len(frozen['protected']),
        original_ledger_unchanged=True,new_native_calls=4,combined_native_calls=16,
        original_questions_and_complete_passages_unchanged=True,unchanged_native_sampler_and_budgets=True,
        no_output_grammar=True,no_selection_call=True,no_truncation=True,product_acceptance=False,
        regression=dict(tests=1385,failures=0,errors=0,skipped=0),independent_judgments_filled=0,
        fresh_questions_used=0,no_android_or_product_runtime_change=True,no_download_or_publication=True,
        promotion=False,evidence_sha256=evidence,source_capsule=capsule,
        quality_assessment='See separate assistant review; software/budget checks do not establish source entailment.'))
    print('Audit passed:4new/16combined calls;1385tests;'+str(len(frozen['protected']))+'protected files unchanged',flush=True)


if __name__=='__main__':main()
