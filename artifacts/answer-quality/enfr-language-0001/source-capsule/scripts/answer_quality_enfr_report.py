"""Source-review dossier and measured audit for the English/French diagnosis."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import xml.etree.ElementTree as ET
from product.packrag.config import file_sha
from scripts.answer_quality_enfr import ROOT,BASE,PARENT,FIXTURE,LANGUAGES,validate_fixture,verify,write


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();d=a.out.resolve()
    if (d/'FINAL_AUDIT.json').exists():raise RuntimeError('NO_AUDIT_OVERWRITE')
    f,cases=verify(d)
    m=json.loads((d/'measurement-summary.json').read_text(encoding='utf8'))
    assert m['status']=='ENFR_BATCH_COMPLETE_SOURCE_REVIEW_PENDING'
    parents=json.loads((PARENT/'cases.json').read_text(encoding='utf8'));parent_by_id={c['id']:c for c in parents}
    validate_fixture(json.loads(FIXTURE.read_text(encoding='utf8')),parents)
    rows=[json.loads(x) for x in (d/'records.jsonl').read_text(encoding='utf8').splitlines()]
    calls=[json.loads(x) for x in (d/'native-calls.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(rows)==len(calls)==len(cases)==20
    assert [c['cumulative_observed_call_index'] for c in calls]==list(range(37,57))
    reviews={}
    for case in parents:
        r=json.loads((d/'reviews'/(case['id']+'.json')).read_text(encoding='utf8'))
        assert r['case']==case['id'] and {j['language'] for j in r['rows']}==set(LANGUAGES)
        for j in r['rows']:reviews[(case['id'],j['language'])]=j
    for row,case,call in zip(rows,cases,calls,strict=True):
        assert (row['case'],row['language'])==(case['case'],case['language'])==(call['case'],call['language'])
        assert row['question']==case['question'] and row['sources']==case['sources']
        assert not row['automatic_acceptance'] and 0<row['emitted_token_count']<=2048
        assert row['prefill_tokens']<=1024 and row['evidence_tokens']<=1200
        if not row['truncated']:assert 0<row['reasoning_partition']<=1028
        assert (call['n_predict'],call['reasoning_budget_tokens'],call['temperature'],call['repeat_penalty'],call['seed'],call['samplers'])==(2048,1024,0,1,0,['temperature'])
        assert not any(k.startswith('grammar') for k in call)
        original=parent_by_id[row['case']]
        assert len(original['sources'])==len(row['sources'])
        for s,old in zip(row['sources'],original['sources'],strict=True):
            assert (s['id'],s['chunk_id'],s['canonical_arabic'],s['canonical_arabic_sha256'])==(old['id'],old['chunk_id'],old['text'],old['text_sha256'])
            assert hashlib.sha256(s['text'].encode('utf8')).hexdigest()==s['translation_sha256']
    supported={c['id'] for c in parents if c['required_articles']};unsupported=set(parent_by_id)-supported
    assert len(supported)==8 and len(unsupported)==2
    stats={}
    for lang in LANGUAGES:
        rs=[r for r in rows if r['language']==lang];js=[reviews[(r['case'],lang)] for r in rs]
        times=[r['host_generation_wall_ms']/1000 for r in rs]
        enough=sum(reviews[(i,lang)]['adequate'] for i in supported)
        stats[lang]=dict(calls=len(rs),supported_requested_core_correct=sum(reviews[(i,lang)].get('requested_core_correct',reviews[(i,lang)]['content_correct']) for i in supported),
            supported_content_faithful=sum(reviews[(i,lang)]['content_correct'] for i in supported),
            supported_fully_adequate=enough,supported_total=8,
            unsupported_requested_fact_withheld=sum(reviews[(i,lang)]['unsupported_correct'] for i in unsupported),
            unsupported_whole_answer_adequate=sum(reviews[(i,lang)]['adequate'] for i in unsupported),unsupported_total=2,
            raw_answers_with_material_errors=sum(j['material_error'] for j in js),target_language_compliance=sum(j['language_ok'] for j in js),
            emitted=sum(r['emitted_token_count'] for r in rs),reasoning_partition=sum(r['reasoning_partition'] or 0 for r in rs),
            reasoning_natural=sum(r['reasoning_end']=='NATURAL_BEFORE_CAP' for r in rs),reasoning_forced=sum(r['reasoning_end']=='BUDGET_FORCED' for r in rs),
            final_truncated=sum(r['truncated'] for r in rs),unknown_reference_answers=sum(bool(r['format_flags']['unknown_ids']) for r in rs),
            generation_seconds=sum(times),mean_generation_seconds=statistics.mean(times),median_generation_seconds=statistics.median(times),
            minimum_generation_seconds=min(times),maximum_generation_seconds=max(times),
            diagnostic_quality_gate=enough>=7 and all(reviews[(i,lang)]['adequate'] for i in unsupported) and not any(j['material_error'] for j in js))
    lines=['# English/French source-based assistant review','',
        'Not independent/legal approval. Content means source-faithful substantive content; requested-core may be right while an extra claim is wrong. Adequate also requires complete support and citations. No target-answer string matching or model judge.','',
        '| Case | Language | Correctness | Completeness | Citation support | Fully adequate |','|---|---|---|---|---|---|']
    for c in parents:
        for lang in LANGUAGES:
            j=reviews[(c['id'],lang)];lines+=['| '+c['id']+' | '+lang+' | '+j['correctness']+' | '+j['completeness']+' | '+j['citation_support']+' | '+str(j['adequate'])+' |']
    for c in parents:
        lines+=['','## '+c['id'],'']
        for lang in LANGUAGES:lines+=['### '+lang,'',reviews[(c['id'],lang)]['notes'],'']
    (d/'ASSISTANT_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    msa=json.loads((PARENT/'RESULTS.json').read_text(encoding='utf8'))['cells']['1024']
    write(d/'RESULTS.json',dict(status='ENFR_MEASURED_NEITHER_FULLY_QUALIFIED',new_native_calls=20,cumulative_observed_calls=56,
        supported=8,partial_supported=2,unsupported=2,cells=stats,
        msa1024_reference=dict(supported_adequate=msa['supported_adequate'],unsupported_requested_fact_withheld=msa['unsupported_requested_fact_correctly_withheld'],
            mean_generation_seconds=msa['mean_generation_seconds'],reasoning_forced=msa['budget_forced']),
        review_method='Assistant source-based correctness/completeness/qualification/citation review, not independent or answer-string matching',
        translation_limit='Assistant-authored nonofficial development translations, familiar seen questions, no independent translation validation',
        no_english_french_retrieval_test=True,production_promotion=False))
    suite=ET.parse(BASE/'enfr-regression-0001/junit.xml').getroot().find('testsuite')
    assert [int(suite.attrib[k]) for k in ('tests','failures','errors','skipped')]==[1400,0,0,0]
    with (d/'independent-review.csv').open(encoding='utf-8-sig') as fcsv:blank=list(csv.DictReader(fcsv))
    assert len(blank)==20 and all(not r[k] for r in blank for k in ('correctness','completeness','citation_support','qualifications','language_compliance','reviewer','notes'))
    paths=[ROOT/'scripts/answer_quality_enfr.py',Path(__file__),FIXTURE,ROOT/'product/tests/test_enfr_diagnostic.py',
        ROOT/'docs/adr/ADR-015-english-french-generator-comparison.md',ROOT/'docs/m5/ENGLISH_FRENCH_GENERATOR_RESULTS.md']
    capsule={}
    for path in paths:
        name=path.relative_to(ROOT).as_posix();target=d/'source-capsule'/name
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
        capsule[name]=file_sha(path);assert file_sha(target)==capsule[name]
    evidence={p.relative_to(d).as_posix():file_sha(p) for p in d.rglob('*') if p.is_file() and 'source-capsule' not in p.parts and p.name!='FINAL_AUDIT.json'}
    write(d/'FINAL_AUDIT.json',dict(status='ENFR_DIAGNOSTIC_AUDITED_NO_PROMOTION',new_native_calls=20,cumulative_observed_calls=56,
        new_allocation=20,prior36unchanged=True,protected_files_verified_at_preparation_and_run_end=len(f['protected']),
        paired_canonical_source_ids_order_and_hashes_preserved=True,actual_translated_text_hashes_verified=True,
        native_pins_and_sampler_unchanged=True,reasoning_cap=1024,total_cap=2048,context=3072,prefill_cap=1024,
        no_product_source_pack_or_android_changes=True,no_download_or_publication=True,
        regression=dict(tests=1400,failures=0,errors=0,skipped=0),independent_judgments_filled=0,
        automatic_product_acceptance=False,production_promotion=False,source_capsule=capsule,evidence_sha256=evidence))
    print(json.dumps(stats,indent=2),flush=True)
    print('Audit:20new/56cumulative calls;1400tests; original Arabic and user edits preserved',flush=True)


if __name__=='__main__':main()
