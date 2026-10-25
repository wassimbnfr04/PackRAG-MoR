"""Translation fixtures preserve the already selected evidence and boundaries."""
from copy import deepcopy
import json
import re
import pytest
from product.packrag.config import RuntimeContractError
from scripts.answer_quality_enfr import FIXTURE,PARENT,validate_fixture,translate_case,messages


def data():
    return json.loads(FIXTURE.read_text(encoding='utf8')),json.loads((PARENT/'cases.json').read_text(encoding='utf8'))


def test_exact_frozen_scope_and_translation_inventory():
    f,c=data();validate_fixture(f,c)
    assert len(f['questions'])==10 and len(f['sources'])==11


@pytest.mark.parametrize('language,old,new',[('en','does not exceed eighteen','under eighteen'),('fr','ne dépasse pas dix-huit','est inférieur à dix-huit')])
def test_age_boundary_cannot_be_silently_changed(language,old,new):
    f,c=data();f['sources']['a231'][language]=f['sources']['a231'][language].replace(old,new)
    with pytest.raises(RuntimeContractError,match='QUALIFIER'):validate_fixture(f,c)


def test_question_user_age_cannot_change():
    f,c=data();f['questions']['F03']['en']=f['questions']['F03']['en'].replace('16','18')
    with pytest.raises(RuntimeContractError,match='QUESTION_NUMERIC'):validate_fixture(f,c)


def test_no_new_article_or_source_may_be_added():
    f,c=data();f['sources']['extra']=dict(en='new fact',fr='nouveau fait')
    with pytest.raises(RuntimeContractError,match='SCOPE'):validate_fixture(f,c)


def test_matched_pair_preserves_ids_order_canonical_hashes_and_whole_passages():
    f,c=data();case=next(x for x in c if x['id']=='F06')
    en=translate_case(case,f,'en');fr=translate_case(case,f,'fr')
    assert [(s['id'],s['chunk_id'],s['canonical_arabic_sha256']) for s in en['sources']]==[(s['id'],s['chunk_id'],s['canonical_arabic_sha256']) for s in fr['sources']]
    for pair in (en,fr):
        user,evidence=messages(pair)
        assert not re.search(r'[\u0600-\u06ff]',user)
        assert all(s['text'] in evidence for s in pair['sources'])
    assert en['sources'][0]['text']!=fr['sources'][0]['text']


def test_empty_source_probe_stays_empty_in_both_languages():
    f,c=data();case=next(x for x in c if x['id']=='F09')
    for lang in ('en','fr'):
        pair=translate_case(case,f,lang);user,evidence=messages(pair)
        assert pair['sources']==[] and '[S1]' not in user
