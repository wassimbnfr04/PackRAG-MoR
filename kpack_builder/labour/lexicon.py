"""Pack-owned multilingual lay vocabulary. Expansion affects sparse search only."""
import argparse
from pathlib import Path
from product.packrag.normalization import normalize
from product.packrag.query_unicode import contains_alias
from .common import CorpusError,read_jsonl,sha_bytes,write_json,write_jsonl

# Assistant-authored candidate mappings;anchors are literal source substrings.
# These are not a dictionary of legally equivalent terms or a Darija model claim.
TERMS=[
 (35,'licenciement','licenciement', [('fr','renvoi'),('fr','viré'),('ar','الفصل من العمل'),('darija','طردوني')]),
 (43,'préavis','préavis',[('fr','délai avant départ'),('ar','أجل الإخطار'),('darija','البريافي')]),
 (52,'indemnité de licenciement','indemnité',[('fr','argent après renvoi'),('ar','تعويض الفصل'),('darija','تعويض الطرد')]),
 (13,"période d'essai","période d'essai",[('fr','essai au travail'),('ar','فترة الاختبار'),('darija','بيريود ديسي')]),
 (16,'contrat à durée déterminée','durée déterminée',[('fr','CDD'),('ar','عقد محدد المدة'),('darija','كونطرا محددة')]),
 (16,'contrat à durée indéterminée','durée indéterminée',[('fr','CDI'),('ar','عقد غير محدد المدة'),('darija','كونطرا دائمة')]),
 (231,'congé annuel payé','congé annuel payé',[('fr','vacances payées'),('ar','العطلة السنوية'),('darija','الكونجي ديال العام')]),
 (152,'congé de maternité','congé de maternité',[('fr','congé grossesse'),('ar','إجازة الأمومة'),('darija','كونجي الولادة')]),
 (161,'allaitement','allaiter',[('fr','pause pour nourrir le bébé'),('ar','استراحة الرضاعة'),('darija','نرضع ولدي')]),
 (201,'heures supplémentaires','heures supplémentaires',[('fr','heures en plus'),('ar','الساعات الإضافية'),('darija','السوايع الزايدة')]),
 (184,'durée normale du travail','durée normale',[('fr','horaire hebdomadaire'),('ar','مدة الشغل العادية'),('darija','شحال ديال السوايع فالخدمة')]),
 (356,'salaire minimum légal','salaire minimum légal',[('fr','SMIG'),('fr','SMAG'),('ar','الحد الأدنى للأجر'),('darija','السميگ')]),
 (24,'Caisse nationale de sécurité sociale','Caisse nationale de sécurité sociale',[('fr','CNSS'),('ar','الصندوق الوطني للضمان الاجتماعي'),('darija','الضمان الاجتماعي')]),
 (9,'liberté syndicale','syndical',[('fr','adhésion au syndicat'),('ar','الحرية النقابية'),('darija','النقابة')]),
 (104,'convention collective de travail','convention collective de travail',[('fr','accord collectif'),('ar','اتفاقية الشغل الجماعية'),('darija','اتفاقية جماعية')]),
 (32,'suspension pour maladie','maladie',[('fr','arrêt maladie'),('ar','التوقف بسبب المرض'),('darija','توقفت حيت مريض')]),
 (34,'démission','démission',[('fr','quitter mon boulot'),('ar','الاستقالة'),('darija','بغيت نخرج من الخدمة')]),
 (72,'certificat de travail','certificat de travail',[('fr','attestation de travail'),('ar','شهادة العمل'),('darija','شهادة الخدمة')]),
 (73,'solde de tout compte','solde de tout compte',[('fr','solde final'),('ar','تصفية كل حساب'),('darija','صولدو كونط')]),
 (350,"prime d'ancienneté","prime d'ancienneté",[('fr','prime des années'),('ar','علاوة الأقدمية'),('darija','البريم ديال الاقدمية')]),
 (143,'âge minimum admission travail','quinze',[('fr','travail des enfants'),('ar','سن التشغيل'),('darija','ولد صغير باغي يخدم')]),
 (24,'santé sécurité travail','santé',[('fr','danger au boulot'),('ar','الصحة والسلامة'),('darija','الخطر فالخدمة')]),
 (144,'salariés handicapés','handicap',[('fr','travailleur handicapé'),('ar','الأجير في وضعية إعاقة'),('darija','عامل عندو إعاقة')]),
 (36,'plainte contre employeur','plainte',[('fr','porter plainte contre mon patron'),('ar','شكاية ضد المشغل'),('darija','شكيت بالباطرون')])]


def validate_entries(entries,articles):
    sources={a['id']:a for a in articles};ids=set()
    for r in entries:
        if r['id'] in ids or r['use']!='fts_query_expansion_only' or r['verification_status']!='extracted_candidate':raise CorpusError('LEXICON_CONTRACT')
        ids.add(r['id']);a=sources.get(r['source_id']);s,e=r['source_start'],r['source_end']
        if not a or not 0<=s<e<=len(a['canonical_text']) or a['canonical_text'][s:e]!=r['source_anchor'] or a['text_sha256']!=r['source_sha256']:
            raise CorpusError('LEXICON_SOURCE_BINDING')
        if r['target_articles']!=[a['article']] or not r['term'].strip() or not r['legal_term'].strip():raise CorpusError('LEXICON_TARGET')


def expand_fts(question,entries,max_additions=8):
    needle=normalize(question);matched=[];additions=[]
    for r in sorted(entries,key=lambda x:(-len(x['term']),x['id'])):
        # FTS term extraction sorts/deduplicates words. It cannot test phrases:
        # intervening words would destroy a valid alias or invent a reordered one.
        alias=normalize(r['term'])
        if contains_alias(needle,alias):
            matched.append(r['id'])
            if r['legal_term'] not in additions and len(additions)<max_additions:additions.append(r['legal_term'])
    return dict(original_question=question,sparse_query=' '.join([question]+additions),added_terms=additions,matched_entries=matched,
        dense_query=question,generator_question=question)


def build(workspace):
    p=Path(workspace);articles=read_jsonl(p/'extracted/articles_fr.jsonl');by_num={a['article']:a for a in articles};rows=[]
    for n,legal,anchor,aliases in TERMS:
        a=by_num[n];s=a['canonical_text'].casefold().find(anchor.casefold())
        if s<0:raise CorpusError('LEXICON_ANCHOR_MISSING:'+str(n)+':'+anchor)
        raw=a['canonical_text'][s:s+len(anchor)]
        for language,term in [('fr',legal)]+aliases:
            rows.append(dict(id='lex:'+sha_bytes((str(n)+language+term).encode())[:24],term=term,language=language,legal_term=legal,
                target_articles=[n],target_topic_hint=legal,source_id=a['id'],source_start=s,source_end=s+len(raw),source_anchor=raw,
                source_sha256=a['text_sha256'],verification_status='extracted_candidate',owner_verified=False,machine_generated=True,
                method='assistant-authored-source-anchored-candidate-table-v1',model=None,prompt=None,date='2026-10-29',
                use='fts_query_expansion_only',provenance='Static candidate mapping in lexicon.TERMS;anchor proves topic presence,not translation equivalence.',
                ambiguity='May broaden search incorrectly;not an exact alias/admission signal.'))
    validate_entries(rows,articles);write_jsonl(p/'extracted/lexicon.jsonl',rows)
    write_json(p/'reports/lexicon.json',dict(status='PASS_SOURCE_ANCHORS_SEARCH_ONLY_CANDIDATES',entries=len(rows),concepts=len(TERMS),
        owner_verified=0,dense_query_changes=0,generator_changes=0,max_sparse_additions=8,
        limitations=['Assistant-authored vocabulary,not expert translation','CNSS/SMIG mappings identify topics,not full external rules/current rates',
        'Phrase matching can miss inflections and spelling variants','Darija search mapping does not establish Darija answer capability']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);a=p.parse_args();print('Lexicon entries:',len(build(a.workspace)))


if __name__=='__main__':main()
