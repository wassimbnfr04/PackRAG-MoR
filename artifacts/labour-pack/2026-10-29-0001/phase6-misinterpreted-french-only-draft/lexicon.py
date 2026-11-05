"""Pack-owned French lay vocabulary. Expansion affects sparse search only."""
import argparse
from pathlib import Path
from product.packrag.normalization import normalize
from product.packrag.query_unicode import word_terms
from .common import CorpusError,read_jsonl,sha_bytes,write_json,write_jsonl

# Assistant-authored candidate mappings;anchors are literal source substrings.
# These are not a dictionary of legally equivalent terms or a claim of legal equivalence.
TERMS=[(35, 'licenciement', 'licenciement', ['renvoi', 'viré']), (43, 'préavis', 'préavis', ['délai avant départ']), (52, 'indemnité de licenciement', 'indemnité', ['argent après renvoi']), (13, "période d'essai", "période d'essai", ['essai au travail']), (16, 'contrat à durée déterminée', 'durée déterminée', ['CDD']), (16, 'contrat à durée indéterminée', 'durée indéterminée', ['CDI']), (231, 'congé annuel payé', 'congé annuel payé', ['vacances payées']), (152, 'congé de maternité', 'congé de maternité', ['congé grossesse']), (161, 'allaitement', 'allaiter', ['pause pour nourrir le bébé']), (201, 'heures supplémentaires', 'heures supplémentaires', ['heures en plus']), (184, 'durée normale du travail', 'durée normale', ['horaire hebdomadaire']), (356, 'salaire minimum légal', 'salaire minimum légal', ['SMIG', 'SMAG']), (24, 'Caisse nationale de sécurité sociale', 'Caisse nationale de sécurité sociale', ['CNSS']), (9, 'liberté syndicale', 'syndical', ['adhésion au syndicat']), (104, 'convention collective de travail', 'convention collective de travail', ['accord collectif']), (32, 'suspension pour maladie', 'maladie', ['arrêt maladie']), (34, 'démission', 'démission', ['quitter mon boulot']), (72, 'certificat de travail', 'certificat de travail', ['attestation de travail']), (73, 'solde de tout compte', 'solde de tout compte', ['solde final']), (350, "prime d'ancienneté", "prime d'ancienneté", ['prime des années']), (143, 'âge minimum admission travail', 'quinze', ['travail des enfants']), (24, 'santé sécurité travail', 'santé', ['danger au boulot']), (144, 'salariés handicapés', 'handicap', ['travailleur handicapé']), (36, 'plainte contre employeur', 'plainte', ['porter plainte contre mon patron'])]


def validate_entries(entries,articles):
    sources={a['id']:a for a in articles};ids=set()
    for r in entries:
        if r['language']!='fr' or r['id'] in ids or r['use']!='fts_query_expansion_only' or r['verification_status']!='extracted_candidate':raise CorpusError('LEXICON_CONTRACT')
        ids.add(r['id']);a=sources.get(r['source_id']);s,e=r['source_start'],r['source_end']
        if not a or not 0<=s<e<=len(a['canonical_text']) or a['canonical_text'][s:e]!=r['source_anchor'] or a['text_sha256']!=r['source_sha256']:
            raise CorpusError('LEXICON_SOURCE_BINDING')
        if r['target_articles']!=[a['article']] or not r['term'].strip() or not r['legal_term'].strip():raise CorpusError('LEXICON_TARGET')


def expand_fts(question,entries,max_additions=8):
    question_terms=word_terms(normalize(question));needle=' '+' '.join(question_terms)+' ';matched=[];additions=[]
    for r in sorted(entries,key=lambda x:(-len(x['term']),x['id'])):
        alias=' '.join(word_terms(normalize(r['term'])))
        if alias and ' '+alias+' ' in needle:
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
        for term in [legal]+aliases:
            language='fr'
            rows.append(dict(id='lex:'+sha_bytes((str(n)+language+term).encode())[:24],term=term,language=language,legal_term=legal,
                target_articles=[n],target_topic_hint=legal,source_id=a['id'],source_start=s,source_end=s+len(raw),source_anchor=raw,
                source_sha256=a['text_sha256'],verification_status='extracted_candidate',owner_verified=False,machine_generated=True,
                method='assistant-authored-source-anchored-candidate-table-v1',model=None,prompt=None,date='2026-10-29',
                use='fts_query_expansion_only',provenance='Static candidate mapping in lexicon.TERMS;anchor proves topic presence,not translation equivalence.',
                ambiguity='May broaden search incorrectly;not an exact alias/admission signal.'))
    validate_entries(rows,articles);write_jsonl(p/'extracted/lexicon.jsonl',rows)
    write_json(p/'reports/lexicon.json',dict(status='PASS_SOURCE_ANCHORS_SEARCH_ONLY_CANDIDATES',entries=len(rows),concepts=len(TERMS),
        owner_verified=0,dense_query_changes=0,generator_changes=0,max_sparse_additions=8,
        limitations=['Assistant-authored French vocabulary,not an independent relevance dictionary','CNSS/SMIG mappings identify topics,not full external rules/current rates',
        'Phrase matching can miss inflections and spelling variants','French only under owner instruction;historical multilingual artifacts are archived']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);a=p.parse_args();print('Lexicon entries:',len(build(a.workspace)))


if __name__=='__main__':main()
