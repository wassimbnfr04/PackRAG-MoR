import pytest
from kpack_builder.labour.common import CorpusError,sha_bytes
from kpack_builder.labour.relations import reference_spans,extract_article,validate_relations,build


def row(text,language='fr'):
    return dict(id='test:1',article=1,canonical_text=text,language=language,edition='2011',text_sha256=sha_bytes(text.encode()))


def test_french_lists_ranges_and_external_scope_are_explicit():
    text='articles 189, 190 et 192; articles 352 à 355; article 1098 du code des obligations'
    refs=reference_spans(text,'fr')
    assert [r['numbers'] for r in refs]==[[189,190,192],[352,353,354,355],[1098]]
    assert refs[-1]['external'] and all(text[r['start']:r['end']]==r['raw'] for r in refs)


def test_arabic_header_is_not_self_reference_and_conjunction_range_expands():
    r=row('المادة 1\nوفقا للمواد 2 و3 إلى 5 من هذا القانون','ar')
    refs=extract_article(r)
    assert {v['to_article'] for v in refs if v['to_article']}=={2,3,4,5}
    assert all(v['source_start']>=len('المادة 1\n') for v in refs)


def test_penalty_and_qualification_candidates_never_imply_mandatory():
    a=row("Sont punis d'une amende de 300 à 500 dirhams:article 269,sauf condition plus favorable.")
    rows=extract_article(a);validate_relations(rows,[a])
    assert {'references','penalty_for','exception_of'}<=set(r['type'] for r in rows)
    assert not any(r['mandatory'] for r in rows)
    with pytest.raises(CorpusError,match='MANDATORY'):
        validate_relations([dict(rows[0],mandatory=True)],[a])
    with pytest.raises(CorpusError,match='SOURCE_BINDING'):
        validate_relations([dict(rows[0],source_text='altered')],[a])


def test_reversed_or_excessive_ranges_fail_closed():
    with pytest.raises(CorpusError,match='REFERENCE_RANGE'):reference_spans('articles 8 à 3','fr')
    with pytest.raises(CorpusError,match='REFERENCE_RANGE'):reference_spans('articles 1 à 9999','fr')


def test_french_only_source_rebuild_needs_no_arabic_corpus(tmp_path):
    from kpack_builder.labour.common import write_jsonl
    (tmp_path/'reports').mkdir()
    write_jsonl(tmp_path/'extracted/articles_fr.jsonl',[row('Voir article 2.')])
    rows=build(tmp_path)
    assert rows and all(r['language']=='fr' for r in rows)
    assert not (tmp_path/'extracted/articles_ar.jsonl').exists()
