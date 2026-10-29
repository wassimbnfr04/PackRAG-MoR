from kpack_builder.labour.lexicon import expand_fts


def entry(term,legal,id='1'):return dict(term=term,legal_term=legal,id=id)


def test_expansion_changes_only_sparse_channel():
    q='J’ai été viré'
    r=expand_fts(q,[entry('viré','licenciement')])
    assert r['added_terms']==['licenciement']
    assert r['dense_query']==r['generator_question']==r['original_question']==q


def test_word_boundaries_and_expansion_limit_do_not_match_substrings():
    assert expand_fts('carburateur',[entry('car','licenciement')])['added_terms']==[]
    assert len(expand_fts('un deux trois',[entry('un','a'),entry('deux','b','2'),entry('trois','c','3')],max_additions=2)['added_terms'])==2


def test_darija_alias_is_search_data_not_article_id_admission():
    r=expand_fts('بغيت نعرف صولدو كونط',[entry('صولدو كونط','solde de tout compte')])
    assert r['added_terms']==['solde de tout compte'] and r['dense_query']=='بغيت نعرف صولدو كونط'


def test_all_real_mappings_anchor_to_french_collection_not_arabic_edition():
    from pathlib import Path
    from kpack_builder.labour.common import read_jsonl
    from kpack_builder.labour.lexicon import validate_entries
    p=Path(__file__).resolve().parents[2]/'corpus/labour-code/extracted'
    entries=read_jsonl(p/'lexicon.jsonl');sources=read_jsonl(p/'articles_fr.jsonl')
    validate_entries(entries,sources)
    assert all(':fr:2011-10-26:' in r['source_id'] for r in entries)


def test_phrase_matching_preserves_order_among_surrounding_words():
    aliases=[entry('solde final','solde de tout compte')]
    assert expand_fts('Mon solde final',aliases)['added_terms']==['solde de tout compte']
    assert expand_fts('Mon final solde',aliases)['added_terms']==[]
