import inspect
import pytest
from kpack_builder.labour.cards import make_card,validate_cards
from kpack_builder.labour.common import CorpusError,sha_bytes


def unit(text='Exact law with an exception.'):
    return dict(id='unit1',article=152,article_id='art152',language='fr',breadcrumb='Book › Maternity › Article 152',canonical_text=text,text_sha256=sha_bytes(text.encode()))


def test_author_api_has_no_evaluation_input_and_preserves_source():
    assert list(inspect.signature(make_card).parameters)==['unit','lexicon']
    u=unit();c=make_card(u,[]);validate_cards([c],[u])
    assert c['search_text'].endswith(u['canonical_text']) and c['source_language']=='fr'
    assert len(c['questions'])==6 and c['model'] is None
    assert c['summary_ar_kind']=='navigation_metadata_NOT_substantive_translation'


def test_truncated_search_extract_cannot_masquerade_as_full_source():
    u=unit(' '.join(['word']*80)+'. Sauf exception '+' '.join(['word']*40)+'.');c=make_card(u,[])
    assert c['summary_extract_truncated'] and c['search_text'].endswith(u['canonical_text'])
    assert c['summary_source_span']['text'].rstrip().endswith('.')
    with pytest.raises(CorpusError,match='SOURCE_BINDING'):
        validate_cards([dict(c,source_text_sha256='0'*64)],[u])


def test_arabic_corpus_cannot_be_used_as_active_card_source():
    with pytest.raises(CorpusError,match='MUST_BE_FRENCH'):
        make_card(dict(unit(),language='ar'),[])


def test_numbered_clause_marker_cannot_end_a_summary_extract():
    u=unit(' '.join(['word']*80)+'.\n3. Toutefois '+' '.join(['next']*40)+'.')
    c=make_card(u,[])
    assert not c['summary_source_span']['text'].rstrip().endswith('3.')
