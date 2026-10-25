"""Versioned Arabic contracts portable to a later Kotlin implementation."""
import json
import sqlite3
from pathlib import Path
import pytest

from product.packrag.lang import ar, for_tag
from product.packrag.lang.ar_quantity import quantities

V = json.loads((Path(__file__).resolve().parents[1]/'config/ar-language-v1-vectors.json').read_text(encoding='utf8'))


@pytest.mark.parametrize('row', V['normalization'])
def test_search_normalization_and_guarded_light_forms(row):
    if 'orthographic' in row:
        assert ar.orthographic(row['input']) == row['orthographic']
    if 'light' in row:
        assert ar.light_form(ar.orthographic(row['input'])) == row['light']


@pytest.mark.parametrize('row', V['references'])
def test_typed_references(row):
    if 'error' in row:
        with pytest.raises(ValueError, match=row['error']):
            ar.parse_references(row['input'])
        return
    refs = ar.parse_references(row['input'])
    assert [r.identifier for r in refs if r.kind == 'article'] == row['articles']
    assert [r.identifier for r in refs if r.kind == 'instrument'] == row.get('instruments', [])
    assert all(row['input'][r.start:r.end] == r.text for r in refs)


@pytest.mark.parametrize('row', V['quantities'])
def test_quantity_spans_units_words_and_dialect(row):
    result = quantities(row['input'])
    assert [[q.numerator,q.denominator,q.unit] for q in result] == row['values']
    assert all(row['input'][q.start:q.end] == q.text for q in result)
    assert any(q.dialect for q in result) == row.get('dialect',False)
    assert any(q.ambiguous for q in result) == row.get('ambiguous',False)


def test_language_dispatch_surface_preservation_and_search_symmetry():
    assert for_tag('ar-MA') is ar
    with pytest.raises(ValueError):
        for_tag('fr')
    text = 'وَبِالعُطلة السنوية'
    assert {'وبالعطلة','عطلة'} <= set(ar.search_terms(text))
    assert ar.search_terms(text) == ar.search_terms(text)
    assert text == 'وَبِالعُطلة السنوية'
    assert 'مدرسة' != ar.orthographic('مدرسه')


def test_search_index_and_query_agree_without_changing_canonical_text():
    canonical = 'العُطلة السنوية المؤدى عنها'
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE VIRTUAL TABLE search USING fts5(text)')
        db.execute('INSERT INTO search VALUES(?)', (ar.search_text(canonical),))
        query = ' OR '.join('"'+term+'"' for term in ar.search_terms('بالعطلة'))
        assert db.execute('SELECT count(*) FROM search WHERE search MATCH ?', (query,)).fetchone()[0] == 1
    assert canonical == 'العُطلة السنوية المؤدى عنها'


def test_historical_source_capsule_is_explicit_and_tampering_still_fails(tmp_path):
    import shutil
    from scripts.labour_code_host_pilot import check
    root = Path(__file__).resolve().parents[2]
    data = root/'artifacts/m5/labour-code-articles-0001'
    capsule = root/'artifacts/m5b/protection-0001/pilot-source-capsule'
    assert len(check(data, historical_sources=capsule)['cases']) == 16
    with pytest.raises(RuntimeError, match='Frozen legal pilot source/data changed'):
        check(data)
    shutil.copytree(capsule, tmp_path/'capsule')
    target = tmp_path/'capsule/product/packrag/runtime.py'
    target.write_bytes(target.read_bytes()+b'\n# changed\n')
    with pytest.raises(RuntimeError, match='Frozen legal pilot source/data changed'):
        check(data, historical_sources=tmp_path/'capsule')


@pytest.mark.parametrize('n', range(1,100))
def test_all_two_digit_cardinals(n):
    units = ['صفر','واحد','اثنان','ثلاثة','أربعة','خمسة','ستة','سبعة','ثمانية','تسعة']
    tens = {20:'عشرون',30:'ثلاثون',40:'أربعون',50:'خمسون',60:'ستون',70:'سبعون',80:'ثمانون',90:'تسعون'}
    word = units[n] if n < 10 else 'عشرة' if n == 10 else ('أحد عشر' if n == 11 else 'اثنا عشر' if n == 12 else units[n-10]+' عشر') if n < 20 else (units[n%10]+' و' if n%10 else '')+tens[n//10*10]
    assert quantities(word+' يوما')[0].value == n
