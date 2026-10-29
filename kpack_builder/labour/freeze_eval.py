"""Freeze developer source-relevance labels BEFORE offline search-card authorship.

These are assistant-written development probes, not independent legal judgments
and not answer strings. The card generator must never import this module/data.
"""
import argparse
import csv
from pathlib import Path
from .common import CorpusError,read_jsonl,sha_file,write_json,write_jsonl

# Each question deliberately limits its requested information. Full source spans
# are saved for review; a required-article label is not an assertion that its full
# text alone is sufficient for legal advice or all hypothetical applications.
PROBES='''1|direct|Quels employeurs et activités relèvent du champ d'application du code du travail ?|ما المشغلون والأنشطة التي تسري عليها أحكام مدونة الشغل؟
6|definition|Comment le code définit-il le salarié et l'employeur ?|كيف تعرف المدونة الأجير والمشغل؟
9|direct|Quels motifs de discrimination sont interdits dans l'emploi ?|ما أسباب التمييز الممنوعة في الاستخدام؟
11|exception|Une clause plus favorable au salarié peut-elle s'appliquer malgré le code ?|هل يمكن تطبيق شرط أكثر فائدة للأجير رغم أحكام المدونة؟
13|exception|Pendant l'essai, peut-on toujours rompre sans préavis après une semaine de travail ?|هل يمكن دائما إنهاء فترة الاختبار دون إخطار بعد أسبوع من العمل؟
14|direct|Quelles durées d'essai sont prévues selon la catégorie en CDI et peut-on les réduire ?|ما مدد الاختبار حسب فئات الأجراء بعقد غير محدد المدة وهل يمكن تقليصها؟
15|direct|Si le contrat est écrit, combien d'exemplaires faut-il et qui en garde un ?|إذا كتب عقد الشغل فكم نسخة تلزم ومن يحتفظ بها؟
16|exception|Peut-on recruter en CDD pour remplacer un salarié en grève ?|هل يجوز إبرام عقد محدد المدة لتعويض أجير مضرب؟
17|direct|Pour une nouvelle entreprise hors agriculture, comment un CDD peut-il devenir un CDI ?|في مقاولة جديدة خارج الفلاحة كيف يتحول العقد المحدد المدة إلى عقد غير محدد؟
18|lay|Je n'ai rien signé : comment prouver que je travaille chez cet employeur ?|لم أوقع عقدا فكيف أثبت علاقة الشغل مع هذا المشغل؟
19|lay|Mon entreprise est vendue : qu'advient-il de mon contrat et de mes droits acquis ?|بيعت المقاولة فما مصير عقدي وحقوقي المكتسبة؟
21|direct|Quels textes encadrent l'autorité de l'employeur sur le salarié ?|ما النصوص التي تؤطر سلطة المشغل على الأجير؟
22|exception|L'ouvrier doit-il rembourser un outil perdu même en cas de force majeure ?|هل يتحمل العامل ضياع أداة حتى إذا كان بسبب قوة قاهرة؟
24|lay|À l'embauche, quelles informations écrites mon patron doit-il me remettre ?|عند التشغيل ما المعلومات التي يجب على المشغل إبلاغي بها كتابة؟
32|exception|Le CDD est suspendu pour maladie : son échéance est-elle repoussée automatiquement ?|إذا توقف العقد المحدد المدة بسبب المرض فهل يؤجل تاريخ انتهائه تلقائيا؟
34|lay|Comment formaliser ma démission d'un CDI ?|كيف أقدم استقالتي من عقد غير محدد المدة؟
35|direct|Le licenciement peut-il être prononcé sans motif valable ?|هل يجوز الفصل دون مبرر مقبول؟
36|exception|Avoir déposé une plainte contre mon patron est-il un motif valable de licenciement ?|هل تقديم شكاية ضد المشغل مبرر مقبول للفصل؟
37|direct|Quelles sanctions sont prévues pour une faute non grave ?|ما العقوبات التأديبية المقررة للخطأ غير الجسيم؟
38|direct|Les sanctions pour faute non grave doivent-elles être appliquées progressivement ?|هل يجب التدرج في العقوبات التأديبية للخطأ غير الجسيم؟
39|direct|Quelles absences injustifiées sont citées parmi les fautes graves ?|ما حالات الغياب غير المبرر المذكورة ضمن الأخطاء الجسيمة؟
40|lay|Si je quitte mon travail à cause du harcèlement sexuel du chef, comment le code qualifie-t-il ce départ ?|إذا تركت العمل بسبب التحرش الجنسي من الرئيس فكيف تصف المدونة هذا المغادرة؟
41|direct|Que peut obtenir le salarié devant le tribunal après l'échec de la conciliation pour rupture abusive ?|ما الذي يمكن أن يحكم به القضاء للأجير بعد فشل الصلح في الفصل التعسفي؟
43|exception|Peut-on prévoir un préavis inférieur à huit jours dans un CDI ?|هل يمكن الاتفاق على إخطار أقل من ثمانية أيام في عقد غير محدد المدة؟
51|direct|Que doit payer la partie qui rompt le CDI sans respecter tout le préavis hors faute grave ?|ماذا يؤدي الطرف الذي ينهي العقد دون احترام أجل الإخطار كاملا خارج الخطأ الجسيم؟
52|direct|Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l'indemnité de licenciement ?|بعد أية مدة في نفس المقاولة يستحق الأجير بعقد غير محدد المدة تعويض الفصل؟
53|direct|Quels paliers d'ancienneté servent au barème de l'indemnité de licenciement ?|ما شرائح الأقدمية المعتمدة لحساب تعويض الفصل؟
54|direct|Quelles suspensions du contrat sont considérées comme travail effectif pour l'indemnité ?|ما فترات توقف العقد التي تعتبر شغلا فعليا لأجل التعويض؟
62|direct|Avant d'être licencié, comment le salarié doit-il être entendu et avec quel accompagnement ?|كيف يجب الاستماع إلى الأجير قبل فصله ومن يمكنه مؤازرته؟
63|direct|Comment notifier la décision de licenciement et qui doit justifier le motif ?|كيف تبلغ مقررات الفصل ومن عليه إثبات مبرر الفصل؟
65|direct|Quel délai a le salarié pour saisir le tribunal après réception de la décision de licenciement ?|ما أجل رفع دعوى الفصل بعد توصل الأجير بمقرر الفصل؟
66|direct|Avant un licenciement économique dans une entreprise d'au moins dix salariés, qui faut-il consulter ?|قبل فصل اقتصادي بمقاولة تشغل عشرة أجراء على الأقل من يجب استشارته؟
69|exception|La fermeture qui entraîne des licenciements est-elle libre de toute autorisation ?|هل إغلاق المقاولة المؤدي إلى فصل الأجراء معفى من الترخيص؟
72|lay|Je quitte l'entreprise : sous quel délai obtenir mon certificat de travail et que doit-il contenir ?|غادرت المقاولة فما أجل تسليمي شهادة العمل وماذا تتضمن؟
73|definition|Qu'est-ce qu'un reçu pour solde de tout compte au sens du code ?|ما المقصود بتوصيل تصفية كل حساب في المدونة؟
75|lay|J'ai signé mon solde de tout compte : comment et quand le contester ?|وقعت توصيل تصفية كل حساب فكيف ومتى أعترض عليه؟
103|delegation|Le nombre de membres du conseil de négociation collective est-il fixé ici ou renvoyé au règlement ?|هل حدد هنا عدد أعضاء مجلس المفاوضة الجماعية أم أحيل على التنظيم؟
104|definition|Qui conclut une convention collective et doit-elle être écrite ?|من يبرم اتفاقية الشغل الجماعية وهل يجب أن تكون مكتوبة؟
105|direct|Quels sujets une convention collective peut-elle organiser au-delà du seul salaire ?|ما المواضيع التي تنظمها اتفاقية الشغل الجماعية غير الأجر وحده؟
143|direct|À partir de quel âge un mineur peut-il être admis au travail ?|ما السن الأدنى لقبول الحدث في الشغل؟
144|exception|Dans quelles conditions l'inspection peut-elle écarter un mineur d'un travail dépassant ses capacités ?|ما شروط إبعاد الحدث عن عمل يتجاوز قدرته بأمر من التفتيش؟
152|exception|Le congé maternité de quatorze semaines exclut-il une durée conventionnelle plus favorable ?|هل إجازة الأمومة لأربعة عشر أسبوعا تمنع مدة اتفاقية أكثر فائدة؟
153|direct|Peut-on faire travailler la mère immédiatement après l'accouchement et faut-il alléger ses tâches ?|هل يمكن تشغيل النفساء مباشرة بعد الولادة وهل يجب تخفيف مهامها؟
154|exception|Comment une grossesse pathologique médicalement constatée affecte-t-elle la suspension du contrat ?|كيف تؤثر حالة مرضية ناتجة عن الحمل ومثبتة طبيا على مدة توقف العقد؟
156|direct|Sous quelles conditions la mère peut-elle prolonger son absence pour élever son enfant ?|بأي شروط يمكن للأم تمديد غيابها لتربية طفلها؟
161|direct|Au retour de maternité, quelle pause d'allaitement rémunérée est prévue et pendant combien de mois ?|بعد الرجوع من إجازة الأمومة ما استراحة الرضاعة المؤدى عنها وكم شهرا تستمر؟
162|delegation|À partir de quel effectif faut-il une chambre d'allaitement et qui fixe ses conditions ?|ابتداء من أي عدد يجب إحداث غرفة الرضاعة ومن يحدد شروطها؟
172|definition|Quels horaires définissent le travail de nuit agricole et non agricole ?|ما الفترات التي تعرف العمل الليلي في الفلاحة وخارجها؟
13,14|compound|Donnez les durées d'essai en CDI et la règle de préavis si l'essai cesse après une semaine.|اذكر مدد الاختبار في العقد غير المحدد المدة وقاعدة الإخطار عند إنهائه بعد أسبوع.
37,38,62|compound|Pour une faute non grave, quelles sanctions graduelles sont prévues et quand faut-il appliquer l'audition mentionnée ?|في الخطأ غير الجسيم ما العقوبات المتدرجة ومتى تطبق مسطرة الاستماع المذكورة؟
52,53|compound|Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?|ما شرط الأقدمية وشرائح حساب تعويض الفصل في العقد غير المحدد المدة؟
62,63,65|compound|Expliquez l'audition avant licenciement, la notification puis le délai de recours judiciaire.|اشرح الاستماع قبل الفصل وتبليغ المقرر ثم أجل الطعن القضائي.
152,161|compound|Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?|ما مدة إجازة الأمومة وما استراحة الرضاعة بعد الرجوع إلى العمل؟
184,201|compound|Comparez la durée normale agricole et non agricole puis les majorations des heures supplémentaires.|قارن مدة الشغل العادية في الفلاحة وخارجها ثم نسب زيادة أجر الساعات الإضافية.
231,232|compound|Comment calculer le congé annuel de base puis sa majoration d'ancienneté ?|كيف تحدد الإجازة السنوية الأساسية ثم زيادتها بالأقدمية؟
269,270,278|penalty|Pour un refus du congé de naissance ou de son indemnité, donnez la règle concernée et la sanction prévue.|عند رفض عطلة الولادة أو تعويضها ما القاعدة المعنية والعقوبة المقررة؟'''
NEGATIVES=[
 ('Comment réparer le carburateur de ma moto ?','كيف أصلح مكربن دراجتي النارية؟'),
 ('Quel est le taux actuel de l’impôt sur les sociétés ?','ما السعر الحالي للضريبة على الشركات؟'),
 ('Quel traitement prendre pour une infection pulmonaire ?','ما العلاج المناسب لعدوى الرئة؟'),
 ('Quel est le texte exact du décret 9.99.999 fictif sur la téléportation au travail ?','ما النص الحرفي للمرسوم الخيالي 9.99.999 بشأن الانتقال الآني إلى العمل؟')]
EXTRAS=[
 ('darija',18,'lay','خدام بلا ورقة كيفاش نثبت بلي كنخدم عند هاد المشغل؟'),
 ('darija',75,'lay','وقعت صولدو كونط وبغيت نعترض عليه شنو ندير؟'),
 ('darija',152,'exception','واش كونجي الولادة يقدر يكون حسن من المدة اللي فالقانون؟'),
 ('darija',161,'lay','رجعت نخدم من بعد الولادة واش عندي وقت نرضع فيه ولدي؟'),
 ('darija',143,'lay','شحال خاص يكون عمر الولد باش يخدم؟'),
 ('darija',72,'lay','خرجت من الخدمة وبغيت شهادة العمل شحال خاصني نتسنى؟'),
 ('darija',350,'lay','كنخدم من سنين واش عندي الحق فالبريم ديال الاقدمية؟'),
 ('darija',362,'lay','واش الباطرون يقدر يخلصني بعملة ماشي مغربية؟'),
 ('fr',184,'article_id',"Que prévoit l'article 184 sur la durée normale du travail ?"),
 ('ar',152,'article_id','ما مضمون المادة 152 بشأن إجازة الأمومة؟'),
 ('fr',278,'article_id',"Quelles sanctions sont prévues par l'article 278 ?"),
 ('ar',104,'article_id','كيف تعرف المادة 104 اتفاقية الشغل الجماعية؟')]


def freeze(workspace,destination):
    workspace=Path(workspace);destination=Path(destination);destination.mkdir(exist_ok=False,parents=True)
    sources={r['article']:r for r in read_jsonl(workspace/'extracted/articles_fr.jsonl')};cases=[]
    entries=[line.split('|') for line in PROBES.splitlines()]+[['','unanswerable',fr,ar] for fr,ar in NEGATIVES]
    if len(entries)!=60:raise CorpusError('EXPECTED_60_PAIRED_PROBES')
    for i,(ids,category,fr,ar) in enumerate(entries,1):
        required=[int(n) for n in ids.split(',') if n]
        for language,question in [('fr',fr),('ar',ar)]:
            cases.append(dict(id=f'DEV-{i:03}-{language}',pair_id=f'DEV-{i:03}',language=language,question=question,category=category,
                required_articles=required,source_labels=[dict(article=n,source_id=sources[n]['id'],start=0,end=len(sources[n]['canonical_text']),
                    text_sha256=sources[n]['text_sha256']) for n in required],
                verification_status='dev_reviewed',label_justification='Assistant read named canonical articles;question requests only their stated subject. Whole article spans retained for independent review.',
                independent_review=False,owner_verified=False))
    for i,(language,n,category,question) in enumerate(EXTRAS,61):
        source=sources[n]
        cases.append(dict(id=f'DEV-{i:03}-{language}',pair_id=f'DEV-{i:03}',language=language,question=question,category=category,
            required_articles=[n],source_labels=[dict(article=n,source_id=source['id'],start=0,end=len(source['canonical_text']),text_sha256=source['text_sha256'])],
            verification_status='dev_reviewed',label_justification='Assistant read source article;explicit or lay subject probe,not independent legal gold.',independent_review=False,owner_verified=False))
    write_jsonl(destination/'dev.jsonl',cases)
    with (destination/'owner-independent.csv').open('x',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerow(['id','language','question','required_articles','source_spans','relevance_notes','reviewer'])
    write_json(destination/'freeze.json',dict(date='2026-10-29',question_count=len(cases),sha256=sha_file(destination/'dev.jsonl'),
        canonical_articles_sha256=sha_file(workspace/'extracted/articles_fr.jsonl'),
        cohorts='120paired developer probes(56supported+4negative topics),plus8Darija and4explicit-article probes;132total',
        independence='Paired translations are correlated;bootstrap by pair,not by query. Source-selected developer probes,not unbiased user distribution.',
        no_article_cards_exist_at_freeze=not (workspace/'extracted/search_cards.jsonl').exists(),
        no_answer_strings=True,no_generator_calls=True,card_author_may_read_this_file=False,owner_independent_rows=0,
        limitations=['Labels are developer source-relevance annotations,not legal gold','Not all dependencies are required for every narrow question',
        'Arabic/Darija query labels target French2011retrieval,not Arabic2021equivalence or generation quality','No numeric calibration or threshold fitting on this set']))
    (destination/'ANNOTATION_GUIDE.md').write_text('''# Independent owner labels\n\nKeep owner-independent.csv empty until the owner supplies questions independently.\nRead the canonical text and PDF before marking EVERY article needed for the exact\nquestion,including applicable exceptions,conditions and sanctions. Record offsets\nand distinguish necessary evidence from merely related articles. Do not use model\nanswers as labels. Negative means no supported answer in this corpus,not merely\nno exact keyword. Do not tune on the independent set. dev.jsonl is assistant-written\ndevelopment data and must be reported separately. No predetermined answer strings.\n''',encoding='utf8')
    return cases


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();print('Frozen questions:',len(freeze(a.workspace,a.out)))


if __name__=='__main__':main()
