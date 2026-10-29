"""French-source topic candidates for bounded harness ablations,not legal advice."""
import argparse
import csv
from pathlib import Path
from .common import CorpusError,read_jsonl,write_json,write_jsonl

# Names/ranges follow the inspected French hierarchy. Core seeds are developer
# issue-spotting hypotheses,not a claim that every question needs every member.
TOPICS=[
 ('Champ application',1,5,[1]),('Définitions',6,8,[6]),('Droits et faveur',9,12,[9,11]),
 ('Période essai',13,14,[13,14]),('Formation contrat',15,19,[15,16,17]),('Obligations parties',20,25,[21,22,24]),
 ('Cautionnement',26,31,[26]),('Suspension',32,33,[32]),('Cessation CDI',34,42,[34,35,36]),('Discipline',37,40,[37,38,39]),
 ('Préavis',43,51,[43,51]),('Indemnité licenciement',52,60,[52,53]),('Audition notification recours',61,65,[62,63,65]),
 ('Licenciement économique',66,71,[66,67]),('Certificat travail',72,72,[72]),('Solde tout compte',73,78,[73,75]),
 ('Voyageur représentant placier',79,85,[79]),('Sous entreprise',86,91,[86,91]),('Négociation collective',92,103,[92,101,103]),
 ('Convention collective',104,134,[104,105]),('Ouverture entreprises',135,137,[135]),('Règlement intérieur',138,142,[138,140]),
 ('Admission mineurs',143,151,[143,144]),('Maternité allaitement',152,165,[152,154,161]),('Handicap',166,171,[166,170]),
 ('Travail nuit',172,178,[172]),('Travaux interdits',179,183,[179,180]),('Durée normale',184,195,[184,189,190]),
 ('Heures supplémentaires',196,204,[196,201]),('Repos hebdomadaire',205,216,[205]),('Fêtes et jours fériés',217,230,[217,230]),
 ('Congé annuel payé',231,268,[231,232,240]),('Congé naissance',269,270,[269,270]),('Maladie accident',271,273,[271]),
 ('Absences et sanctions',274,278,[274,276,278]),('Contrôle durée',279,280,[279]),('Hygiène sécurité',281,301,[281,301]),
 ('Colis lourds',302,303,[302]),('Médecine travail',304,331,[304,305,310]),('Conseil et comités sécurité',332,344,[332,336]),
 ('Détermination salaire',345,361,[350,356,361]),('Paiement salaires',362,375,[362,370,375]),('Pourboires',376,381,[376]),
 ('Garanties salaire',382,391,[382]),('Économats',392,394,[392]),('Prescription',395,395,[395]),('Syndicats',396,429,[396,397,425]),
 ('Délégués élections',430,463,[430,440,450]),('Comité entreprise',464,469,[464]),('Représentants syndicaux',470,474,[470]),
 ('Intermédiation recrutement',475,494,[475]),('Emploi temporaire',495,506,[495]),('Embauchage mobilité internationale',507,519,[507,512,516]),
 ('Promotion emploi',520,525,[522]),('Retraite',526,529,[526]),('Inspection et infractions',530,548,[532,533,539]),
 ('Conflits collectifs conciliation arbitrage',549,585,[549,551,567]),('Dispositions finales',586,589,[586])]


def validate_topics(topics,articles):
    valid={a['article'] for a in articles if a['canonical_text']};seen=set()
    if not 40<=len(topics)<=60:raise CorpusError('TOPIC_COUNT')
    for t in topics:
        members=t['core_articles']+t['related_articles']
        if t['id'] in seen or not t['core_articles'] or len(set(members))!=len(members) or not set(members)<=valid:
            raise CorpusError('TOPIC_MEMBERS')
        seen.add(t['id'])
        if t['verification_status']!='extracted_candidate' or t['mandatory']:raise CorpusError('TOPIC_REVIEW_BOUNDARY')


def build(workspace):
    p=Path(workspace);articles=read_jsonl(p/'extracted/articles_fr.jsonl');valid={a['article'] for a in articles if a['canonical_text']}
    assignments={h['article']:h for h in read_jsonl(p/'extracted/article_hierarchy_fr.jsonl')}
    relations=read_jsonl(p/'extracted/relations_candidates.jsonl');rows=[]
    for i,(name,s,e,core) in enumerate(TOPICS,1):
        members=set(range(s,e+1))&valid
        rows.append(dict(id=f'topic:{i:02}',name=name,language='fr',source_edition='2011-10-26',core_articles=core,
            related_articles=sorted(members-set(core)),source_hierarchy_ids=sorted({n for a in members for n in assignments[a]['hierarchy_path']}),
            linked_relations=[r['id'] for r in relations if r['language']=='fr' and r['from_article'] in members and r['type'] in ('defines','penalty_for','delegates_to')],
            verification_status='extracted_candidate',mandatory=False,owner_verified=False,machine_generated=True,model=None,prompt=None,date='2026-10-29',
            method='assistant-authored-hierarchy-range-and-core-seed-candidates-v1',
            justification='Range follows French hierarchy;core seeds are unverified issue-spotting candidates,not exhaustive sufficiency labels.',
            use='bounded_harness_topic_expansion_only',limitations='Do not inject entire topic;related membership does not establish necessity.'))
    validate_topics(rows,articles);write_jsonl(p/'extracted/topics.jsonl',rows)
    with (p/'reports/topics_review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','core_articles','related_articles','verification_status','owner_decision','owner_notes'])
        for t in rows:w.writerow([t['id'],t['name'],','.join(map(str,t['core_articles'])),','.join(map(str,t['related_articles'])),t['verification_status'],'',''])
    write_json(p/'reports/topics.json',dict(status='PASS58FRENCH_SOURCE_TOPIC_CANDIDATES',topics=len(rows),
        covered_canonical_articles=len(set(a for t in rows for a in t['core_articles']+t['related_articles'])),
        owner_verified=0,mandatory=0,selection='Developer core seeds plus hierarchy-related ranges;not empirical evaluation labels',
        limitations=['Not expert-curated sufficient evidence sets','Broad conflicts/syndicate topics require owner subdivision/review','Topic expansion is a bounded noise/coverage ablation only']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);a=p.parse_args();print('Topics:',len(build(a.workspace)))


if __name__=='__main__':main()
