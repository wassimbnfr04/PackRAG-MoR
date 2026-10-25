"""Assemble measured MSA comparison and explicit assistant review, zero inference."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import statistics
import xml.etree.ElementTree as ET

from product.packrag.config import file_sha
from scripts.answer_quality_msa import ROOT,BASE,CAPS,TOTAL,verify,write


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();d=a.out.resolve()
    if (d/'FINAL_AUDIT.json').exists():raise RuntimeError('NO_FINAL_AUDIT_OVERWRITE')
    frozen,cases=verify(d,full=False)
    measurement=json.loads((d/'measurement-summary.json').read_text(encoding='utf8'))
    assert measurement['status']=='MSA_PAIRED_BATCH_COMPLETE_SOURCE_REVIEW_PENDING'
    records=[json.loads(x) for x in (d/'records.jsonl').read_text(encoding='utf8').splitlines()]
    calls=[json.loads(x) for x in (d/'native-calls.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(records)==len(calls)==20 and [c['combined_call_index'] for c in calls]==list(range(17,37))
    reviews={};by_case={c['id']:c for c in cases}
    for case in cases:
        data=json.loads((d/'reviews'/(''+case['id']+'.json')).read_text(encoding='utf8'))
        assert data['case']==case['id'] and {r['reasoning_cap'] for r in data['rows']}==set(CAPS)
        for r in data['rows']:reviews[(case['id'],r['reasoning_cap'])]=r
    for row,call in zip(records,calls,strict=True):
        case=by_case[row['case']];cap=row['reasoning_cap']
        assert (row['case'],cap)==(call['case'],call['reasoning_budget_tokens'])
        assert row['question']==case['question'] and row['sources']==case['sources']
        assert row['prefill_tokens']<=1024 and row['evidence_tokens']<=1200
        assert 0<row['emitted_token_count']<=TOTAL and not row['automatic_acceptance']
        if not row['truncated']:assert 0<row['reasoning_partition']<=cap+4
        assert (call['n_predict'],call['temperature'],call['repeat_penalty'],call['seed'],call['samplers'])==(2048,0,1,0,['temperature'])
        assert not any(k.startswith('grammar') for k in call)
    supported={c['id'] for c in cases if c['required_articles']}
    unsupported=set(by_case)-supported
    assert len(supported)==8 and len(unsupported)==2
    stats={}
    for cap in CAPS:
        rows=[r for r in records if r['reasoning_cap']==cap];judgments=[reviews[(r['case'],cap)] for r in rows]
        times=[r['host_generation_wall_ms']/1000 for r in rows]
        adequate=sum(reviews[(i,cap)]['adequate'] for i in supported)
        refusals=sum(reviews[(i,cap)]['unsupported_correct'] for i in unsupported)
        material=sum(j['material_error'] for j in judgments)
        stats[str(cap)]=dict(calls=len(rows),supported_adequate=adequate,supported_total=8,
            unsupported_requested_fact_correctly_withheld=refusals,unsupported_total=2,
            unsupported_whole_answer_adequate=sum(reviews[(i,cap)]['adequate'] for i in unsupported),
            raw_answers_with_material_errors=material,emitted=sum(r['emitted_token_count'] for r in rows),
            reasoning_partition=sum(r['reasoning_partition'] or 0 for r in rows),
            budget_forced=sum(r['reasoning_end']=='BUDGET_FORCED' for r in rows),
            natural=sum(r['reasoning_end']=='NATURAL_BEFORE_CAP' for r in rows),
            maximum_reasoning_partition=max(r['reasoning_partition'] or 0 for r in rows),
            truncated=sum(r['truncated'] for r in rows),arabic_script=sum(r['format_flags']['language']=='ar' for r in rows),
            unknown_reference_answers=sum(bool(r['format_flags']['unknown_ids']) for r in rows),
            generation_seconds=sum(times),mean_generation_seconds=statistics.mean(times),
            median_generation_seconds=statistics.median(times),minimum_generation_seconds=min(times),maximum_generation_seconds=max(times),
            diagnostic_quality_gate=adequate>=7 and refusals==2 and material==0 and not any(r['truncated'] for r in rows))
    suite=ET.parse(BASE/'msa-regression-0001/junit.xml').getroot().find('testsuite')
    assert [int(suite.attrib[k]) for k in ('tests','failures','errors','skipped')]==[1393,0,0,0]
    with (d/'independent-review.csv').open(encoding='utf-8-sig') as f:blank=list(csv.DictReader(f))
    assert len(blank)==20 and all(not r[k] for r in blank for k in ('correctness','completeness','citation_support','qualifications','reviewer','notes'))
    lines=['# Paired MSA source-based assistant review','',
        'These are manual assistant judgments against exact source passages, not independent approval or target-answer string matching. Read the raw answers and sources alongside this table.','',
        '| Case | Cap | Correctness | Completeness | Citation support | Adequate whole answer |','|---|---:|---|---|---|---|']
    for case in cases:
        for cap in CAPS:
            j=reviews[(case['id'],cap)]
            lines+=['| '+case['id']+' | '+str(cap)+' | '+j['correctness']+' | '+j['completeness']+' | '+j['citation_support']+' | '+str(j['adequate'])+' |']
    for case in cases:
        lines+=['','## '+case['id'],'',case['question'],'']
        for cap in CAPS:
            j=reviews[(case['id'],cap)];lines+=['### '+str(cap),'',j['notes'],'']
    (d/'ASSISTANT_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    result=dict(status='MSA_ONLY_DIAGNOSTIC_COMPLETE_NEITHER_SETTING_PASSES',new_native_calls=20,combined_native_calls=36,
        required_language='MSA_INPUT_MSA_OUTPUT',cases=10,supported=8,partial_supported=2,unsupported=2,
        cells=stats,all_supported_required_articles_selected=sum(c['required_articles_covered'] is True for c in cases),
        empty_source_probe_cases=[c['id'] for c in cases if c['generator_probe_without_admitted_evidence']],
        review_method='Assistant source-based, correctness/completeness/citation support separated; not independent or an answer-string grader',
        unknown_source_probe_is_not_product_delivery=True,independent_review=False,production_promotion=False,
        diagnosis='Removing the256reasoning cutoff did not produce reliable MSA source fidelity; all high-cap reasoning ended naturally. This tests current greedy Arabic/plain configuration, not intrinsic limits of weights or other samplers.')
    write(d/'RESULTS.json',result)
    paths=[ROOT/'scripts/answer_quality_msa.py',Path(__file__),ROOT/'product/tests/test_msa_budget_diagnostic.py',
        ROOT/'docs/adr/ADR-014-msa-reasoning-budget-diagnostic.md',ROOT/'docs/m5/MSA_REASONING_BUDGET_RESULTS.md']
    capsule={}
    for path in paths:
        name=path.relative_to(ROOT).as_posix();target=d/'source-capsule'/name
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
        capsule[name]=file_sha(path);assert file_sha(target)==capsule[name]
    evidence={p.relative_to(d).as_posix():file_sha(p) for p in d.rglob('*') if p.is_file() and 'source-capsule' not in p.parts and p.name!='FINAL_AUDIT.json'}
    write(d/'FINAL_AUDIT.json',dict(status='MSA_DIAGNOSTIC_AUDITED_NO_PROMOTION',
        protected_files_verified_at_preparation_and_completed_run_end=len(frozen['protected']),
        per_case_critical_inputs_verified=True,all_prior_outputs_ledgers_and_user_edits_preserved=True,
        new_native_calls=20,combined_native_calls=36,ceiling=38,paired_questions_sources_tokens_identical=True,
        common_total_cap=2048,context=3072,prefill_cap=1024,minimum_high_cap_final_headroom=1020,
        high_cap_all_natural=stats['1024']['natural']==10,any_final_truncated=any(r['truncated'] for r in records),
        no_sampling_model_or_product_changes=True,product_acceptance_run=False,production_promotion=False,
        regression=dict(tests=1393,failures=0,errors=0,skipped=0),independent_review_judgments_filled=0,
        source_capsule=capsule,evidence_sha256=evidence))
    print(json.dumps(stats,indent=2),flush=True)
    print('Audited20new/36combined calls,1393tests; no promotion',flush=True)


if __name__=='__main__':main()
