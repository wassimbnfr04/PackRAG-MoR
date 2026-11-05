import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

out = Path(__file__).resolve().parent
corpus = Path('corpus/labour-code')
dataset = corpus/'evaluation/dev-0002/dev.jsonl'
source = corpus/'extracted/articles_fr.jsonl'
def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]

articles = {r['article']: r for r in rows(source)}
cases = [dict(r, cohort='existing-development', support='unsupported' if not r['required_articles'] else 'supported')
         for r in rows(dataset) if r['language']=='fr']
new = [
('fr','compound','Je suis en CDI depuis onze ans et six mois dans la même entreprise. Je suis licencié et je ne connais pas la moyenne de mes salaires. Expliquez la condition de service, les tranches applicables, le traitement de la fraction d’année, la base salariale et l’effet possible d’une convention plus favorable. Que manque-t-il pour chiffrer le montant ?', [52,53,55], 'partial'),
('fr','compound','Avant, au moment et après la notification d’un licenciement, comment distinguer le délai pour être entendu, celui de remise de la décision et celui pour saisir le tribunal ? Quels événements déclenchent ces trois délais ?', [62,63,65], 'supported'),
('fr','compound','L’employeur envisage une mise à pied pour faute non grave. Quels rang et plafond s’appliquent à cette sanction, comment les sanctions progressent-elles et quelles garanties d’audition sont pertinentes ?', [37,38,62], 'supported'),
('fr','comparison','Une activité agricole et une activité non agricole ont chacune des heures supplémentaires à 20 h 30 un jour ordinaire. Quelle durée annuelle normale et quelle majoration faut-il distinguer pour chacune ?', [184,201], 'supported'),
('fr','compound','Pour un salarié adulte, comment distinguer l’ouverture du droit au congé annuel payé, le rythme d’acquisition et le supplément lié aux périodes de cinq années de service ? Quel plafond limite ce supplément ?', [231,232], 'supported'),
('fr','compound','Le salarié souhaite prendre son congé de naissance en plusieurs fois. Quelles conditions s’appliquent aux dates et à l’accord, quand son indemnité est-elle versée, et que prévoit le code si elle n’est pas payée ?', [269,270,278], 'supported'),
('fr','comparison','Deux salariés en période d’essai ont travaillé dix jours et ne sont pas accusés de faute grave. L’un est payé à la quinzaine et l’autre au mois. Le préavis est-il le même ?', [13], 'supported'),
('fr','qualification','Après avoir repris le travail à la suite d’un accouchement, une salariée souhaite prendre sa pause d’allaitement en une seule fois. À quelles conditions et pendant quelle période le texte lui permet-il de le faire ?', [161], 'supported'),
('fr','partial','Je souhaite contester mon licenciement mais je ne connais que la date de signature de la décision. Quel événement déclenche le délai prévu par le code et pouvez-vous calculer la dernière date de recours à partir de ce seul renseignement ?', [65], 'partial'),
('fr','partial','Je suis en CDI et mon employeur m’a licencié, mais je ne vous ai pas dit depuis quand je travaille dans cette entreprise. Quelle condition de service le texte prévoit-il et pouvez-vous décider si je la remplis ?', [52], 'partial'),
('fr','unsupported','Quelle est l’adresse électronique personnelle de l’inspecteur du travail qui traitera mon dossier ?', [], 'unsupported'),
('fr','unsupported','Quel est le numéro de dossier que le tribunal a attribué à mon recours individuel ?', [], 'unsupported'),
('en','comparison','If a worker is paid weekly and has worked at least one week, how does notice during probation without gross misconduct differ from notice for a dismissal after the trial period without gross misconduct?', [13], 'supported'),
('en','procedure','How must a dismissal decision be delivered to an employee, and what needs to accompany it and go to the labour inspector?', [63,64], 'supported'),
('en','comparison','Compare ordinary overtime at 5:30 a.m. in agricultural and non-agricultural work. What changes if the overtime is on the worker’s weekly rest day?', [201], 'supported'),
('en','partial','What does the code say about the standard maternity leave for a worker with a medical certificate, and can you tell whether her particular collective agreement grants more time if I have not provided the agreement?', [152], 'partial'),
('en','comparison','For a long-serving worker, what distinguishes a seniority bonus from the seniority bands used to calculate dismissal indemnity?', [53,350], 'supported'),
('en','unsupported','What private tracking number did my employer use to mail my dismissal decision?', [], 'unsupported'),
]
for i,(lang,category,question,required,support) in enumerate(new,1):
    labels = [dict(article=n,source_id=articles[n]['id'],start=0,end=len(articles[n]['canonical_text']),
                   text_sha256=articles[n]['text_sha256']) for n in required]
    cases.append(dict(id=f'GPU-NEW-{i:02d}-{lang}',language=lang,category=category,question=question,
                      required_articles=required,source_labels=labels,cohort='new-wording',support=support))
assert len(cases)==80 and len({r['id'] for r in cases})==80
assert len({r['question'].strip() for r in cases})==80
assert Counter(r['language'] for r in cases)=={'fr':74,'en':6}
for row in cases:
    assert row['required_articles']==[s['article'] for s in row['source_labels']]
    for span in row['source_labels']:
        item=articles[span['article']]
        assert item['id']==span['source_id'] and item['text_sha256']==span['text_sha256']
        assert 0 <= span['start'] < span['end'] <= len(item['canonical_text'])
with (out/'questions.jsonl').open('x',encoding='utf8',newline='\n') as f:
    for row in cases:
        f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')
with (out/'manual-review.csv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['case','blind_arm','correctness','completeness','claim_support','citation_precision','missing_information',
                     'answer_language','material_error','manual_pass','notes'])
    for row in cases:
        for arm in range(1,6):
            writer.writerow([row['id'],f'A{arm}',*(['']*9)])
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
manifest = dict(question_count=len(cases),languages=dict(Counter(r['language'] for r in cases)),
                cohorts=dict(Counter(r['cohort'] for r in cases)),support=dict(Counter(r['support'] for r in cases)),
                source_dataset_sha256=sha(dataset),canonical_sources_sha256=sha(source),
                question_manifest_sha256=sha(out/'questions.jsonl'),pack_sha256=sha(Path('export/labour-code-L3-android-dev-0001.kpack')),
                inference_calls=0,benchmark_status='PREPARED_AWAITING_APPROVAL')
(out/'freeze.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
print(json.dumps(manifest,indent=2))
