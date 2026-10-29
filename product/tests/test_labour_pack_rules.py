import pytest
from kpack_builder.labour.common import CorpusError,sha_bytes
from kpack_builder.labour.rules import QUANTITY,make_rule,validate_rules


def article():
    t='La salariée bénéficie de quatorze semaines, sauf clause favorable.'
    return dict(id='art152',article=152,canonical_text=t,text_sha256=sha_bytes(t.encode()),language='fr',edition='2011-10-26')


def test_literal_rule_and_quantity_spans_do_not_claim_semantic_approval():
    a=article();r=make_rule(a,[]);validate_rules([r],[a],expected_count=1)
    assert r['rule']['text']==a['canonical_text'] and r['subject_status'].startswith('UNPARSED')
    assert r['quantities'][0]['value']['text']=='quatorze' and r['quantities'][0]['unit']['text']=='semaines'
    assert r['quantities'][0]['normalized_value'] is None


def test_edited_span_or_fabricated_owner_review_is_rejected():
    a=article();r=make_rule(a,[])
    with pytest.raises(CorpusError,match='SPAN_BINDING'):
        validate_rules([dict(r,rule=dict(r['rule'],text='invented'))],[a],expected_count=1)
    with pytest.raises(CorpusError,match='REVIEW_BOUNDARY'):
        validate_rules([dict(r,owner_verified=True)],[a],expected_count=1)


def test_percent_ranges_and_number_words_preserve_literal_values():
    text='5% puis 300 à 500 dirhams et aucun jour.'
    assert [(m['value'],m['unit']) for m in QUANTITY.finditer(text)]==[('5','%'),('300 à 500','dirhams')]
