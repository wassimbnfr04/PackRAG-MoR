from fractions import Fraction
from types import SimpleNamespace
import threading
import pytest
from product.packrag.quantity_provenance import facts,validate_quantities
from product.packrag.plain_policy import PLAIN_FR,validate_plain
from product.packrag.generator import LlamaBackend


@pytest.mark.parametrize('text,value,unit',[
    ('quatorze semaines',14,'week'),('14 semaines',14,'week'),('un jour et demi',Fraction(3,2),'day'),
    ('1,5 jour',Fraction(3,2),'day'),('une demi-heure',Fraction(1,2),'hour'),
    ('vingt-quatre heures',24,'hour'),('trente jours',30,'day'),('2 496 heures',2496,'hour'),
    ('dix-huit ans',18,'year'),('une seule fois',1,'count'),('three days',3,'day'),('€14',14,'currency:€')])
def test_opt_in_french_quantity_words_digits_units_and_fractions(text,value,unit):
    parsed=facts(text,language='fr')
    assert len(parsed)==1 and parsed[0].value==value and parsed[0].unit==unit


def test_french_opt_in_does_not_change_historical_default_parser():
    assert not facts('quatorze semaines')
    assert facts('quatorze semaines',language='fr')


def test_faithful_digit_rendering_of_french_word_quantity_is_not_falsely_rejected():
    evidence=[SimpleNamespace(text='Le congé dure quatorze semaines, sauf stipulations plus favorables.')]
    result=validate_plain('hidden</think>Le congé est de 14 semaines, sous réserve de stipulations plus favorables. [S1]',evidence,'Quelle durée ?')
    assert result.state=='ANSWER_ACCEPTED' and result.quantity_provenance
    assert all(q['origin']=='SOURCE' for q in result.quantity_provenance)


@pytest.mark.parametrize('text',['quinze semaines','14 jours','€14'])
def test_unsupported_quantities_and_changed_units_fail_closed(text):
    output=validate_plain('hidden</think>Le congé dure '+text+'. [S1]',[SimpleNamespace(text='quatorze semaines')],'Quelle durée ?')
    assert output.state=='OUTPUT_REJECTED'


@pytest.mark.parametrize('answer,truncated',[
    ('Texte sans référence',False),('Texte. [S2]',False),('<think>reopened',False),('Texte. [S1]',True)])
def test_citation_control_and_truncation_guards_are_retained(answer,truncated):
    result=validate_plain('private</think>'+answer,[SimpleNamespace(text='Source')],'Question',truncated=truncated)
    assert result.state!='ANSWER_ACCEPTED'


def test_numeric_contract_does_not_claim_a_duration_cap_is_a_claim_deadline():
    output=validate_plain('hidden</think>Le délai de prescription est de trente jours. [S1]',
        [SimpleNamespace(text='Le congé ne dépasse pas trente jours.')],'Quel délai ?')
    assert output.state=='ANSWER_ACCEPTED'
    assert 'semantic-review-required' in output.checks


def test_user_age_is_allowed_only_with_attribution_and_not_a_fabricated_source_quote():
    reason,ledger=validate_quantities("Vous avez 17 ans.",'Le minimum est quinze ans.',"J'ai dix-sept ans.",language='fr')
    assert reason is None and ledger[0]['origin']=='USER'
    reason,_=validate_quantities('Le minimum est 17 ans.','Le minimum est quinze ans.',"J'ai dix-sept ans.",language='fr')
    assert reason
    reason,_=validate_quantities('Vous avez 17 ans.','Le minimum est quinze ans.','Le document dit que le minimum est dix-sept ans.',language='fr')
    assert reason


def test_native_plain_profile_keeps_actual_budget_without_a_protocol_grammar():
    backend=LlamaBackend.__new__(LlamaBackend);backend._mutex=threading.Lock();backend.generation_policy=PLAIN_FR
    backend.tokenize=lambda *args,**kwargs:[42]
    recorded=[]
    def request(endpoint,body):
        recorded.append(body)
        return dict(content='hidden</think>Source. [S1]',tokens=[41,42,7,8],stop_type='eos',truncated=False,timings={})
    backend.request=request
    prompt=SimpleNamespace(tokens=(1,2,3),max_new_tokens=2048,generation_policy=PLAIN_FR,
        representations=[SimpleNamespace(text='Source')])
    generated=backend.generate(prompt)
    assert recorded[0]['prompt']==[1,2,3] and 'grammar' not in recorded[0]
    assert recorded[0]['reasoning_budget_tokens']==1024 and recorded[0]['n_predict']==2048
    assert generated.timings['reasoning_token_count']==2


def test_v2_allows_only_nonfactual_labels_without_rewriting_final():
    from product.packrag.plain_policy import PLAIN_FR_V2,validate_plain_final
    final='Le congé est de quatorze semaines. [S1]\n\nExplication des points demandés :\n\nUne durée plus favorable reste possible. [S1]'
    evidence=[SimpleNamespace(text='quatorze semaines, sauf stipulations plus favorables')]
    assert validate_plain('hidden</think>'+final,evidence,'Question').state=='OUTPUT_REJECTED'
    output=validate_plain_final(final,evidence,'Question',policy=PLAIN_FR_V2)
    assert output.state=='ANSWER_ACCEPTED' and output.text==final


@pytest.mark.parametrize('heading',['Le congé est interdit :','**Le congé dure quinze semaines** :','Explication des points demandés et une nouvelle règle :'])
def test_v2_does_not_exempt_factual_or_arbitrary_headings(heading):
    from product.packrag.plain_policy import validate_plain_final
    output=validate_plain_final(heading+'\n\nLe congé est de quatorze semaines. [S1]',
        [SimpleNamespace(text='quatorze semaines')],'Question')
    assert output.state=='OUTPUT_REJECTED' and output.reason=='uncited_paragraph'


def test_v2_quantity_must_be_supported_by_that_paragraphs_sources():
    from product.packrag.plain_policy import validate_plain_final
    evidence=[SimpleNamespace(text='quatorze semaines'),SimpleNamespace(text='trente jours')]
    final='Le plafond est de trente jours. [S1]\n\nLa durée est de trente jours. [S2]'
    assert validate_plain('hidden</think>'+final,evidence,'Question').state=='ANSWER_ACCEPTED'
    assert validate_plain_final(final,evidence,'Question').state=='OUTPUT_REJECTED'


def test_final_only_validation_never_fakes_or_accepts_a_reasoning_delimiter():
    from product.packrag.output import validate_final
    assert validate_final('Texte. [S1]',{'S1'}).state=='ANSWER_ACCEPTED'
    assert validate_final('</think>Texte. [S1]',{'S1'}).state=='GENERATION_UNUSABLE'


def test_v2_runtime_contract_explicitly_records_french_locale():
    from product.packrag.plain_policy import PLAIN_FR_V2
    from product.packrag.config import PROFILE
    profile=PLAIN_FR_V2.runtime_profile(PROFILE)
    assert profile['product_language']=='fr' and profile['decoding_contract']=='plain-cited-fr-v2'
    assert profile['prefill_tokens_cap']+profile['generated_tokens_cap']==profile['context_tokens']
