"""Regression expectations from the independent deterministic post-run audit."""
from dataclasses import replace
import pytest
from product.packrag.grounded_policy import GROUNDED,grounded_units
from product.packrag.grounded_validation import validate_grounded,numeric_tokens
from product.packrag.parent_evidence import group_key
from product.packrag.generator_api import Generated
from product.packrag.runtime import PackRAG
from product.packrag.packs import SessionRegistry
from product.packrag.retrieval import Query
from product.tests.test_runtime_contracts import active,UnitEncoder,UnitTokenizer


@pytest.mark.parametrize('source,answer',[
    ('The threshold is 12 degrees.','The threshold is -12 degrees.'),
    ('The threshold is -12 degrees.','The threshold is 12 degrees.'),
    ('The delay is 12 minutes.','The delay is 12% of the interval.'),
    ('The amount is $12.','The amount is €12.'),
])
def test_changed_numeric_sign_marker_or_currency_cannot_be_an_accepted_explanation(source,answer):
    out=validate_grounded('</think>ANSWER:\n'+answer+' [S1]\nQUOTES:\nU1 [S1]',
                          grounded_units([source]),'What does the source specify?')
    assert out.state=='QUOTES_ONLY' and out.reason=='numeric_not_in_cited_units'


def test_numeric_markers_normalize_without_losing_value_identity():
    assert numeric_tokens('−١٢ ١٢٪ $ １２ ٨٫٥٪')=={'-12','12%','$12','8.5%'}
    assert numeric_tokens('12')!=numeric_tokens('-12')


@pytest.mark.parametrize('article,parent',[(None,' '),(' ',None),('', '\t')])
def test_empty_or_blank_parent_ids_never_group_a_document(article,parent):
    row=dict(source_id='same',sha256_original='original',article=article,parent_section_id=parent)
    assert group_key(('pack','v','sha'),row) is None


def test_all_displayed_quote_sources_have_exportable_immutable_bindings(active):
    pack,_=active
    class Backend(UnitTokenizer):
        metadata={'test':'SYNTHETIC_QUOTE_SOURCE_BINDING'}
        generation_policy=GROUNDED
        def generate(self,prompt):
            units=grounded_units(r.text for r in prompt.representations)
            assert len(units)>=2
            sensor=next(u for u in units if '74' in u.text)
            final='ANSWER:\nThe operating limit is 74 °C. ['+sensor.source+']\nQUOTES:\n'+'\n'.join(u.reference for u in units)
            return Generated('private</think>'+final,False,(1,2),{})
    registry=SessionRegistry();registry.activate(pack)
    result=PackRAG(registry,UnitEncoder(),Backend(),GROUNDED).answer(Query('Aster-9 and Helix-R operating temperature','2026-10-24'))
    assert result['state']=='ANSWER_ACCEPTED'
    quote_sources={q['source'] for q in result['grounded']['quotes']}
    assert quote_sources=={source['id'] for source in result['sources']}==set(result['citations'])
    assert 'private' not in str(result)
