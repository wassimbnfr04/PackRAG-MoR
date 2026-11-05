from types import SimpleNamespace
import pytest
from product.packrag.evidence_layout import render_unit_layout,fingerprint,letters
from product.packrag.config import RuntimeContractError


def unit(text,start,end,name):
    return SimpleNamespace(id=name,start=start,end=end,text=text[start:end],text_sha256=fingerprint(text[start:end]))


def test_complete_units_retain_conditions_and_exact_nonwhitespace_characters():
    text='يستحق العامل يومين. ما لم يرد شرط أفضل.'
    cut=text.index('ما لم')
    view=render_unit_layout(text,[unit(text,0,cut,'rule'),unit(text,cut,len(text),'condition')])
    assert letters(view.text)==letters(text)
    assert view.canonical_sha256==fingerprint(text)
    assert len(view.spans)==2 and view.applied
    assert '\n\n' in view.text


def test_no_annotations_does_not_guess_or_drop_source_structure():
    text='A complete source\nwith its existing format.'
    view=render_unit_layout(text,[])
    assert view.text==text and not view.applied


@pytest.mark.parametrize('attack',['missing_condition','overlap','altered','split_word'])
def test_invalid_layout_never_becomes_an_evidence_view(attack):
    text='Rule applies unless condition.';cut=text.index('unless')
    rows=[unit(text,0,cut,'rule'),unit(text,cut,len(text),'condition')]
    if attack=='missing_condition':rows=rows[:1]
    if attack=='overlap':rows[1]=unit(text,cut-1,len(text),'condition')
    if attack=='altered':rows[1].text='different condition'
    if attack=='split_word':rows=[unit(text,0,2,'a'),unit(text,2,len(text),'b')]
    with pytest.raises(RuntimeContractError):render_unit_layout(text,rows)
