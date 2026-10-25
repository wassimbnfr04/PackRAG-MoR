"""No source expansion or frozen evaluation-input substitution."""
import json
from types import SimpleNamespace
import pytest
from scripts.m5b_product_check import freeze,check,verify_small_pack,CASES
from scripts.labour_code_fixture import chunks,SOURCE_SHA


def test_product_run_scope_rejects_full_corpus_or_different_source():
    rows=[dict(article=r['article'],sha256_original=SOURCE_SHA) for r in chunks()]
    verify_small_pack(SimpleNamespace(chunks=rows))
    with pytest.raises(RuntimeError,match='SCOPE_VIOLATION'):
        verify_small_pack(SimpleNamespace(chunks=rows+[dict(article='1',sha256_original=SOURCE_SHA)]))
    with pytest.raises(RuntimeError,match='SCOPE_VIOLATION'):
        verify_small_pack(SimpleNamespace(chunks=[dict(r,sha256_original='0'*64) for r in rows]))


def test_frozen_product_questions_cannot_be_changed_after_freeze(tmp_path):
    directory=tmp_path/'frozen'
    freeze(directory)
    d=check(directory)
    assert all(c['human_review']=='PENDING' for c in d['cases'])
    d['cases'][0]['question']='Changed after freezing'
    (directory/'dataset.json').write_text(json.dumps(d),encoding='utf8')
    with pytest.raises(RuntimeError,match='FROZEN_PRODUCT_CHECK_INPUT_CHANGED'):
        check(directory)
