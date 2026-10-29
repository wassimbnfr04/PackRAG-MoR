import pytest
from kpack_builder.labour.alignment import compare,quantities,signals,verify_snapshot
from kpack_builder.labour.common import CorpusError,sha_bytes


def test_digit_provenance_unicode_and_number_words_are_separate():
    s='quatorze semaines, ١٤ jours et 14 jours'
    q=quantities(s,'fr')
    assert [x['value'] for x in q]==['14','14','14']
    assert q[0]['kind']=='word_component_ambiguous'
    assert all(s[x['start']:x['end']]==x['raw'] for x in q)


def test_arabic_conjunction_word_signal_and_offsets():
    s='أربعة وأربعين ساعة و ٤٤ ساعة'
    assert [x['value'] for x in quantities(s,'ar')]==['4','40','44']
    assert signals(s,'ar')['digit_signature']==[('44',1)]


def test_signal_equality_never_certifies_equivalence():
    c=compare('A text without numbers.','نص بدون أرقام.')
    assert c['status']=='equivalent_candidate'
    assert not c['legal_equivalence_verified'] and not c['owner_verified']


def test_different_quantities_and_absent_text_are_review_candidates():
    assert compare('14 jours','15 يوما')['status']=='divergent_candidate'
    assert compare(None,'نص')['status']=='fr_missing'
    assert compare('texte',None)['status']=='ar_missing'


def test_clause_and_marker_signals_are_exposed_not_translation_claims():
    c=compare('Sauf règle plus favorable\n1- obligation','قاعدة')
    assert {'items','markers'}<=set(c['reasons'])
    assert c['fr_signals']['markers']['favourable']==1


def test_crlf_file_hash_and_lf_offset_hash_are_both_verified(tmp_path):
    p=tmp_path/'snapshot.txt';p.write_bytes(b'first\r\nsecond\r\n')
    raw=sha_bytes(p.read_bytes());normalized=sha_bytes(b'first\nsecond\n')
    assert verify_snapshot(p,raw,normalized)=='first\nsecond\n'
    with pytest.raises(CorpusError,match='SNAPSHOT_PIN'):
        verify_snapshot(p,raw,raw)
