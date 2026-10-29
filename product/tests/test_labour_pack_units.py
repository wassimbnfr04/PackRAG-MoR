import pytest
from kpack_builder.labour.common import CorpusError
from kpack_builder.labour.units import boundary_offsets,split_spans


def count(s):return len(s.split())


def test_short_article_is_whole_and_prefix_participates_in_cap():
    assert split_spans('One rule.','Book ',count)==[(0,9,'whole_article')]
    with pytest.raises(CorpusError,match='INDIVISIBLE'):
        split_spans('One rule.','Large prefix ',count,token_cap=3)


def test_structural_splits_reconstruct_source_without_loss_or_overlap():
    s='Opening rule.\n1. First item; Second item. Final condition.'
    spans=split_spans(s,'',count,word_target=5,token_cap=8)
    assert ''.join(s[a:b] for a,b,_ in spans)==s and len(spans)>1
    assert all(a in boundary_offsets(s) and b in boundary_offsets(s) for a,b,_ in spans)


def test_decimal_is_not_a_structural_boundary():
    s='Amende de 2.000 à 5.000 dirhams; Deuxième règle.'
    assert all(s[b-1]!='.' or s[b:b+1]!='0' for b in boundary_offsets(s))
    assert len(boundary_offsets(s))==3


def test_indivisible_clause_is_never_arbitrarily_windowed():
    with pytest.raises(CorpusError,match='INDIVISIBLE'):
        split_spans('one two three four five','',count,word_target=2,token_cap=3)


def test_long_but_token_safe_clause_can_exceed_word_heuristic():
    s='one two three four five'
    assert split_spans(s,'',count,word_target=2,token_cap=8)==[(0,len(s),'structural_boundary')]
