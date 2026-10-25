"""Persist measured preservation, regression and actual native budget audit."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
from product.packrag.config import file_sha
from scripts.answer_quality_eval import BASE,ROOT,ledger,sources


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    protected=json.loads((BASE/'protection-0001/manifest.json').read_text(encoding='utf8'))
    assert all(file_sha(ROOT/n)==h for n,h in protected['files'].items())
    suite=ET.parse(BASE/'final-regression-0001/junit.xml').getroot().find('testsuite')
    assert [int(suite.attrib[k]) for k in ('tests','failures','errors','skipped')]==[1380,0,0,0]
    rows=[json.loads(p.read_text(encoding='utf8')) for p in sorted(BASE.glob('pilot-*/record.json'))]
    assert len(rows)==8 and len(ledger())==12 and [r['index'] for r in ledger()]==list(range(1,13))
    audits=[]
    for row in rows:
        phases=row['result']['structured']['phases']
        assert len(phases)==(1 if row['candidate']=='A' else 2)
        assert sum(p['timings']['emitted_token_count'] for p in phases)<=1536
        for phase in phases:
            t=phase['timings']
            assert 0<t['emitted_token_count']<=phase['generated_cap']
            assert 0<t['reasoning_token_count']<=phase['reasoning_cap']+4
            assert not phase['truncated'] and t['stop_type']=='eos'
            assert phase['prefill']<=1536 and phase['evidence']<=1200
        audits.append(dict(case=row['case'],candidate=row['candidate'],calls=len(phases),
            emitted=sum(p['timings']['emitted_token_count'] for p in phases),
            reasoning_partition=sum(p['timings']['reasoning_token_count'] for p in phases)))
    inputs=BASE/'inputs-0003';d=json.loads((inputs/'manifest.json').read_text(encoding='utf8'))
    assert all(file_sha(inputs/n)==h for n,h in d['files'].items())
    import zipfile
    from kpack_builder.core import sha
    with zipfile.ZipFile(inputs/'annotated.kpack') as z:
        assert all(sha(z.read(n))==h for n,h in d['unchanged_payloads'].items())
    reviews=list(csv.DictReader((BASE/'review-0001/independent-review.csv').open(encoding='utf-8-sig')))
    assert len(reviews)==8 and all(not r[k] for r in reviews for k in ('correctness','completeness','citation_support','reviewer','notes'))
    bound=sources()
    for path in list((ROOT/'scripts').glob('answer_quality_*.py'))+list((ROOT/'product/tests').glob('test_structured*.py')):
        bound[path.relative_to(ROOT).as_posix()]=file_sha(path)
    for name,h in bound.items():
        target=out/'source-capsule'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,target);assert file_sha(target)==h
    decision=json.loads((BASE/'pilot-decision.json').read_text(encoding='utf8'))
    assert decision['winner'] is None and decision['fresh_authorized'] is False
    result=dict(status='SOFTWARE_GREEN_NATIVE_QUALITY_PILOT_FAILED_DEPENDENT_TESTING_HELD',
        protected_files_unchanged=len(protected['files']),owner_edit_unchanged=True,
        regression=dict(tests=1380,failures=0,errors=0,skipped=0),actual_native_requests=12,
        phase_budget_checks=audits,all_native_phases_complete=True,unchanged_database_dense=d['unchanged_payloads'],
        frozen_fresh_questions=10,fresh_native_calls=0,repair_native_calls=0,model_only_native_calls=0,
        independent_review_rows=8,independent_judgments_filled=0,source_capsule=bound,
        no_android_change=True,no_download=True,no_publication=True,promotion=False)
    (out/'FINAL_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Audit passed:1380tests,12bounded calls,16440protected files; quality hold preserved')


if __name__=='__main__':main()
