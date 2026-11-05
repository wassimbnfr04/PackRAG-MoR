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


def test_french_lay_phrase_is_search_data_not_article_id_admission():
    q='Je veux contester mon solde final'
    r=expand_fts(q,[entry('solde final','solde de tout compte')])
    assert r['added_terms']==['solde de tout compte'] and r['dense_query']==q
