"""Actual-article fixture/experiment boundaries, not legal accuracy assertions."""
import hashlib
import json
from pathlib import Path
import pytest
from product.packrag.packs import VerifiedPack
from scripts.labour_code_fixture import SOURCE_SHA,chunks,question_cases
from scripts.labour_code_host_pilot import check,CONTROL_CASES,MODEL_ONLY

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'artifacts/m5/labour-code-articles-0001'


def test_actual_article_pack_is_signed_source_scoped_and_not_synthetic_cc0():
    data=check(DATA, historical_sources=ROOT/'artifacts/m5b/protection-0001/pilot-source-capsule')
    assert len(data['cases'])==16 and len(data['rows'])==11
    assert len({r['article'] for r in data['rows']})==9
    with VerifiedPack(DATA/data['pack_path'],[(DATA/data['public_key']).read_bytes()],developer_mode=True) as pack:
        assert pack.manifest['domain']=='law' and pack.manifest['languages']==['ar']
        assert pack.manifest['schema_version']=='1.1'
        assert pack.manifest['calibration']['status']=='UNCALIBRATED'
        for source in pack.source_records:
            assert source['sha256_original']==SOURCE_SHA
            assert source['publisher']=='المملكة المغربية - وزارة العدل'
            assert 'CC0' not in source['license'] and source['source_type']=='official-legislative-text'
            assert source['document_version']=='Consolidated snapshot 2021-02-09'
        rows=[r for r in pack.chunks if r['article']=='14']
        assert len(rows)==2
        assert rows[0]['character_end']<=rows[1]['character_start']
        assert all(r['page_start']<=r['page_end'] for r in pack.chunks)


def test_source_word_numbers_not_silently_rewritten_into_digit_answers():
    rows={r['id']:r['text'] for r in chunks()}
    assert 'خمس عشرة' in rows['a143'] and '15' not in rows['a143']
    assert 'اثني عشر' in rows['a161'] and '12' not in rows['a161']
    assert 'أربعة عشر' in rows['a152']


def test_fresh_questions_are_self_contained_and_expectations_not_model_answers():
    data=question_cases()
    assert len({r['id'] for r in data})==16
    assert len(CONTROL_CASES)==4 and MODEL_ONLY.generated==1536
    ids={r['id'] for r in chunks()}
    assert all(set(case['required_units'])<=ids for case in data)
    assert all(case['human_review']=='PENDING' for case in data)
    assert all('في الحالة نفسها' not in case['question'] for case in data)
    assert {r['category'] for r in data}>={'partial','rule-exception','exception','darija-no-article'}


def test_frozen_official_pdf_hash_and_original_historical_results_untouched():
    path=ROOT/'artifacts/m5/labour-code-source-0001/adala-labour-code-2021.pdf'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SOURCE_SHA
    manifest=json.loads((ROOT/'artifacts/m5/FINAL_HOST_MANIFEST.json').read_text(encoding='utf8'))
    for name in ['artifacts/m5/grounded-host-eval-0001/records.jsonl','artifacts/m5/grounded-host-eval-0001/human-review.csv']:
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['files'][name]['sha256']
