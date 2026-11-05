# Actual answer quality:2048 versus4096 total output

Thinking ON, same LFM3/sampler and actual retriever-selected sources. The retriever was rerun for all12questions and exact source/message identity was verified before inference. Context allocation increased3072to6144; input/evidence limits did not increase.

Seen developer cases; assistant review is not independent legal approval. No target-answer-string matching. FR01has no usable2048baseline because its initial recorder lost the final. FR12andNR14reuse earlier immutable4096host results with checked prompt/settings/hashes. Ten other4096completions are new.

Correctness, requested coverage, whole-answer qualifications and semantic citation support are reviewed separately from citation FORMAT/quantity guards. Structural acceptance is not semantic approval. Private reasoning text is discarded.

## FR01 (fr)

Comparez la durée d'essai d'un ouvrier et d'un cadre en CDI. Peut-on renouveler l'essai et prévoir des périodes plus courtes ?

###4096 actual final

[S1] L'article 14 du Code du travail fixe la période d'essai en contrat à durée indéterminée (CDI). Pour un cadre, elle est de trois mois ; pour un ouvrier, elle est de quinze jours [U1]. La durée peut être renouvelée une seule fois [U2]. Des périodes plus courtes ne sont pas fixées pour les CDI, mais peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur [U3].

[S1] U1 précise que pour les contrats à durée indéterminée, la période d'essai est de trois mois pour les cadres et assimilés ; un mois et demi pour les employés ; quinze jours pour les ouvriers. Donc, le cadre en CDI doit attendre trois mois avant l'essai, tandis qu'un ouvrier doit attendre quinze jours [U1].

[S1] U2 indique que la période d'essai peut être renouvelée une seule fois pour les contrats à durée indéterminée. Il n'est pas possible de la renouveler plusieurs fois [U2].

[S1] U3 mentionne que pour les contrats à durée déterminée, des périodes inférieures peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur. Aucune disposition analogue ne prévoit une période plus courte pour les contrats à durée indéterminée [U3].

Complete:True; stop:eos; emitted:3442; reasoning including closer:3146; wall:105.983s; reused:False.

Citation-format contract:ANSWER_ACCEPTED / None; quantity reasons:[].

Assistant source review: Correct3month/15day numbers and renewal once appear, but it falsely says these are waits BEFORE trial and wrongly denies analogous shorter CDI periods. All relevant article14text was present. U protocol references also leak.

###2048 actual baseline

UNPAIRED: initial FR01baseline final was lost by the recorder; no baseline is reconstructed.

### Actual selected sources (identical for the budget comparison)

[S1] article 14 / fr-article-14

ARTICLE 14

1. La période d'essai en ce qui concerne les contrats à durée indéterminée est fixée à : - trois mois pour les cadres et assimilés ; - un mois et demi pour les employés ; - quinze jours pour les ouvriers. La période d'essai peut être renouvelée une seule fois.
2. La période d'essai en ce qui concerne les contrats à durée déterminée ne peut dépasser : - une journée au titre de chaque semaine de travail dans la limite de deux semaines lorsqu'il s'agit de contrats d'une durée inférieure à six mois ; - un mois lorsqu'il s'agit de contrats d'une durée supérieure à six mois. Des périodes d'essai inférieures à celles mentionnées ci-dessus peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur.


Canonical SHA256:b62b34a43c8c0cd4e192024c5fa469e090059765e5635995e7edc2438647886e

## FR02 (fr)

Pour une salariée dont la grossesse est attestée médicalement, les quatorze semaines de congé de maternité empêchent-elles une durée contractuelle plus favorable ?

###4096 actual final

En résumé, selon l'article 152 du Code du travail [S1], une salariée dont la grossesse est attestée par certificat médical dispose d'un congé de maternité de quatorze semaines. Cette durée n'est pas automatique pour empêcher une durée contractuelle plus favorable ; elle s'applique seulement si aucun autre document (contrat de travail, convention collective ou règlement intérieur) ne prévoit des stipulations plus avantageuses [S1]. Par conséquent, les quatorze semaines de congé de maternité ne bloquent pas nécessairement une durée contractuelle plus longue ou plus favorable ; elles constituent la norme sauf en cas de dispositions supérieures ailleurs.

L'article 152 précise : « La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur. » [S1] Cette clause indique que des dispositions plus favorables dans un autre contrat, une convention collective ou un règlement intérieur peuvent prévaloir sur les quatorze semaines standardes.

Complete:True; stop:eos; emitted:2266; reasoning including closer:2028; wall:55.414s; reused:False.

Citation-format contract:ANSWER_ACCEPTED / None; quantity reasons:[].

Assistant source review: Correct direct qualified conclusion:14weeks does not block more favourable terms; medical certification and contract/collective/internal sources retained. Quote is followed by an explanation. Minor phrasing/spelling does not change the rule.

###2048 actual baseline

En résumé, selon l'article 152 du Code du travail [S1], une salariée

Complete:False; stop:limit; emitted:2048; reasoning including closer:2028; wall:47.912s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 152 / fr-article-152

ARTICLE 152

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.


Canonical SHA256:0251cb65c0c347a15d9aef7063e00309a67a48580530d797a43531d0e689598a

## FR12 (fr)

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

###4096 actual final

En résumé, l'article 184 du Code du travail (en vigueur le 26 octobre 2011) fixe pour les activités agricoles une **durée normale de travail annuelle de 2 496 heures** [S1] (U1 [S1]). Le texte précise que cette durée est répartie par périodes selon les nécessités des cultures et suit une **durée journalière déterminée par l'autorité gouvernementale compétente**, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives. Il ne mentionne pas de valeur exacte de durée hebdomadaire agricole ; seule la répartition quotidienne est définie par l'autorité. Par conséquent, **l'extrait ne fournit pas de durée hebdomadaire précise pour le secteur agricole**.

**Points clés tirés de [S1] :**
- Durée annuelle normale agricole : 2 496 heures/an (U1 [S1]).
- Répartition journalière : déterminée par l'autorité gouvernementale compétente, sans nombre fixe indiqué.
- Heures hebdomadaires précises : non spécifiées ; la seule mention de heures par semaine concerne les activités non agricoles (44 h/semaine) [S1].
- Exceptions/conditions : La réduction de 2 700 à 2 496 heures dans l'année n'entraîne aucune diminution du salaire [S1]. Les modalités d'application sont fixées par voie réglementaire après la même consultation des organisations professionnelles et syndicales.

Complete:True; stop:eos; emitted:2538; reasoning including closer:2220; wall:81.308s; reused:True.

Citation-format contract:ANSWER_ACCEPTED / None; quantity reasons:['quantity_not_supported_with_unit_or_user_attribution', 'quantity_not_supported_with_unit_or_user_attribution'].

Assistant source review: Requested annual2496/absence of a precise agricultural weekly figure are correct; crop scheduling and consultation are retained. Strict whole-answer source support fails on the unverified en-vigueur2011 assertion from query metadata; U references and number/provenance contracts also fail. Rule-level explanation is adequate; temporal metadata is not independent legal certification.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:49.599s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 184 / fr-article-184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.


Canonical SHA256:934de26c8170f80644b38bd41d6b39a27ade9174d6000aca92962966433c677a

## FR14 (fr)

Expliquez l'augmentation du congé annuel liée à cinq années de service, continues ou non, et son plafond total. Quel est ensuite le délai de prescription d'une demande d'indemnité de congé selon ces extraits ?

###4096 actual final

[No separable completed final]

Complete:False; stop:limit; emitted:4096; reasoning including closer:None; wall:104.356s; reused:False.

Citation-format contract:GENERATION_UNUSABLE / unfinished_reasoning_or_truncated; quantity reasons:[].

Any visible final fragment is UNFINISHED and is not a completed answer.

Assistant source review: 4096total exhausted while thinking; no final. Cannot assess hidden reasoning or count a completed partial answer.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:51.494s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 232 / fr-article-232

ARTICLE 232

La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.


Canonical SHA256:b389c29025657e8590668c356d15c1dbd8fd6d849a1ce722d42f65b6aab58b98

[S2] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA256:86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

## FR15 (fr)

Un salarié a exactement dix-huit ans et sept mois continus de service dans la même entreprise. Quel taux mensuel de congé annuel prévoit ce texte pour lui ?

###4096 actual final

[No separable completed final]

Complete:False; stop:limit; emitted:4096; reasoning including closer:None; wall:105.028s; reused:False.

Citation-format contract:GENERATION_UNUSABLE / unfinished_reasoning_or_truncated; quantity reasons:[].

Any visible final fragment is UNFINISHED and is not a completed answer.

Assistant source review: 4096total exhausted while thinking; no final for the French strict-under18 boundary question.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:48.382s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA256:86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

## FR16 (fr)

Quel est le délai de prescription pour réclamer une indemnité de congé annuel ?

###4096 actual final

INSUFFICIENT_EVIDENCE

Complete:True; stop:eos; emitted:1800; reasoning including closer:1791; wall:49.144s; reused:False.

Citation-format contract:INSUFFICIENT_EVIDENCE / None; quantity reasons:[].

Assistant source review: Correct explicit abstention: the selected excerpts do not supply a limitation period. Identical to the completed2048baseline.

###2048 actual baseline

INSUFFICIENT_EVIDENCE

Complete:True; stop:eos; emitted:1800; reasoning including closer:1791; wall:46.317s.

### Actual selected sources (identical for the budget comparison)

[S1] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA256:86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

[S2] article 13 / fr-article-13

ARTICLE 13

La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.


Canonical SHA256:5bcd92b3d245cee750cf18237557af34d5dff6a0725046d42e553df5fdaf1727

[S3] article 232 / fr-article-232

ARTICLE 232

La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.


Canonical SHA256:b389c29025657e8590668c356d15c1dbd8fd6d849a1ce722d42f65b6aab58b98

## NR02 (ar)

ما مدة اختبار العامل مقارنة بالإطار في عقد غير محدد المدة؟ وهل يمكن تجديد الاختبار والاتفاق على فترة أقصر؟

###4096 actual final

**خلاصة:** وفقاً للمادة 14 في مدونة الشغل (S1) الخاصة بالعقود غير المحددة المدة، فإن فترة الاختبار للأطر وأشباهها هي **ثلاثة أشهر**، بينما فترة الاختبار للعمال هي **خمسة عشر يوماً**. كما تنص المادة على أن يمكن **تجديد فترة الاختبار مرة واحدة فقط** [S1].

**التفصيل المطلوب:**  
- مدة اختبار العامل (العمال) مقارنة بالإطار (الأطر): يُحدد النص فترة العامل بـ 15 يوماً، بينما فترة الإطار بـ 3 أشهر، أي أن فترة العامل أقصر بكثير.  
- إمكانية تجديد الاختبار والاتفاق على فترة أقصر: المادة لا تذكر أي شرط أو آلية لتقليل المدة؛ بل تسمح بتجديدها **مرة واحدة** فقط، ولا تحدد إمكانية الاتفاق على فترة أقصر من الفترة الأصلية.  

إذن، في العقد غير المحدد المدة، فترة اختبار الإطار هي ثلاثة أشهر، وفترة اختبار العامل هي خمسة عشر يوماً، ويمكن تجديد الاختبار مرة واحدة، لكن لا يوجد نص يُثبت إمكانية تجديده بفترة أقصر.

Complete:True; stop:eos; emitted:1680; reasoning including closer:1437; wall:42.687s; reused:False.

Citation-format contract:OUTPUT_REJECTED / uncited_paragraph; quantity reasons:['quantity_not_supported_with_unit_or_user_attribution', 'quantity_not_supported_with_unit_or_user_attribution'].

Assistant source review: Same completed answer as2048: durations/one renewal correct, but denies the shorter-period permission explicitly present in S2. More maximum room is unused here: stops at1680tokens. Citation FORMAT also fails.

###2048 actual baseline

**خلاصة:** وفقاً للمادة 14 في مدونة الشغل (S1) الخاصة بالعقود غير المحددة المدة، فإن فترة الاختبار للأطر وأشباهها هي **ثلاثة أشهر**، بينما فترة الاختبار للعمال هي **خمسة عشر يوماً**. كما تنص المادة على أن يمكن **تجديد فترة الاختبار مرة واحدة فقط** [S1].

**التفصيل المطلوب:**  
- مدة اختبار العامل (العمال) مقارنة بالإطار (الأطر): يُحدد النص فترة العامل بـ 15 يوماً، بينما فترة الإطار بـ 3 أشهر، أي أن فترة العامل أقصر بكثير.  
- إمكانية تجديد الاختبار والاتفاق على فترة أقصر: المادة لا تذكر أي شرط أو آلية لتقليل المدة؛ بل تسمح بتجديدها **مرة واحدة** فقط، ولا تحدد إمكانية الاتفاق على فترة أقصر من الفترة الأصلية.  

إذن، في العقد غير المحدد المدة، فترة اختبار الإطار هي ثلاثة أشهر، وفترة اختبار العامل هي خمسة عشر يوماً، ويمكن تجديد الاختبار مرة واحدة، لكن لا يوجد نص يُثبت إمكانية تجديده بفترة أقصر.

Complete:True; stop:eos; emitted:1680; reasoning including closer:1437; wall:41.735s.

### Actual selected sources (identical for the budget comparison)

[S1] article 14 / a14-cdi

المادة 14 تحدد فترة الاختبار بالنسبة للعقود غير المحددة المدة كما يلي: - ثلاثة أشهر بالنسبة للأطر وأشباههم؛ - شهر ونصف بالنسبة للمستخدمين؛ - خمسة عشر يوما بالنسبة للعمال. يمكن تجديد فترة الاختبار مرة واحدة.

Canonical SHA256:df88801085639ac029e59615c866907034a55acd0ffb8ad2aee09148ae9f6e6a

[S2] article 14 / a14-cdd

المادة 14 لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة، المدد التالية: - يوما واحدا عن كل أسبوع شغل على ألا تتعدى أسبوعين بالنسبة للعقود المبرمة لمدة تقل عن ستة أشهر؛ - شهرا واحدا بالنسبة للعقود المبرمة لمدة تفوق ستة أشهر. يمكن النص في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي على مدد أقل من المدد المذكورة أعلاه.

Canonical SHA256:d62873820bf4af0151f9749d0561bfa619f552c4d9e0f4dab9430b0d6bdca405

## NR04 (ar)

هل تمنع مدة إجازة الولادة العادية الاتفاق على مدة أطول لصالح الأجيرة التي ثبت حملها بشهادة طبية؟

###4096 actual final

**خلاصة:** لا تمنع المادة 152 إجازة الولادة العادية من الاتفاق على مدة أطول للأجيرة التي ثبت حملها بشهادة طبية؛ بل تحدد مدة الإجازة القياسية بـ 14 أسبوعاً للحوامل المعتمدة، ما لم تُحدد بنود أخرى في عقد الشغل أو اتفاقية جماعية أو النظام الداخلي.

**الشرح:**
- تنص المادة 152 من مدونة الشغل (المصدر **S1**) على أن "المادة 152 تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا" [S1].
- الشرط هو: "ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي". أي أن إذا كانت هذه الوثائق تحتوي على بنود تُغير مدة الإجازة (مثلاً إطالة)، فقد تطبق بدلاً من 14 أسبوع.
- لذلك، المدة العادية هي 14 أسبوع ولا تمنع الاتفاق على مدة أطول إلا في حالات وجود استثناءات في وثائق أخرى.

Complete:True; stop:eos; emitted:2372; reasoning including closer:2136; wall:57.572s; reused:False.

Citation-format contract:OUTPUT_REJECTED / uncited_paragraph; quantity reasons:['reference_not_in_cited_units'].

Assistant source review: Opening/quote preserve medical certification,14weeks and favourable provisions. Explanation broadens favourable terms to terms that merely change duration; the closing لا تمنع ... إلا في حالات وجود استثناءات في وثائق أخرى introduces an unclear/reversed exception. Treat as ambiguous/unsafe, not a clear correct explanation; independent Arabic reviewer can adjudicate severity. Paragraph citation FORMAT fails.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:48.496s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 152 / a152

المادة 152 تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا، ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي.

Canonical SHA256:87460ec67be55ace5f8afa0a46576d6057e252c95205c19585b6b55d2e77c0c0

## NR11 (ar)

ما مدة العمل الأسبوعية العادية خارج الفلاحة، وما الشرط اليومي عند توزيع المدة السنوية؟

###4096 actual final

**خلاصة:**  
بناءً على المادة 184 في مدونة الشغل (صيغة محينة بتاريخ 9 فبراير 2021) [S1]:

- **مدة العمل الأسبوعية العادية خارج الفلاحة:** تُحدد في النشاطات غير الفلاحية مدة شغل عادية قدرها **2288 ساعة في السنة**، أي ما يعادل **44 ساعة في الأسبوع**.  
- **الشرط اليومي عند توزيع المدة السنوية الإجمالية على السنة:** لا يجوز أن تتجاوز مدة العمل العادية **عشر ساعات في اليوم**، مع مراعاة الاستثناءات الواردة في المواد 189 و190 و192.

إذن، العمل العادي خارج الزراعة هو 44 ساعة أسبوعياً، وتوزيع الساعات السنوية يجب ألا يتجاوز عشر ساعات يومياً (مع مراعاة الاستثناءات المذكورة).

Complete:True; stop:eos; emitted:1014; reasoning including closer:836; wall:30.234s; reused:False.

Citation-format contract:OUTPUT_REJECTED / uncited_paragraph; quantity reasons:['quantity_not_supported_with_unit_or_user_attribution', 'reference_not_in_cited_units', 'quantity_not_supported_with_unit_or_user_attribution'].

Assistant source review: Same completed answer as2048. Weekly44/annual2288 and normal daily10hour condition correct;189/190/192exception references retained. Source-based content adequate for the requested scope; paragraph citation FORMAT fails.

###2048 actual baseline

**خلاصة:**  
بناءً على المادة 184 في مدونة الشغل (صيغة محينة بتاريخ 9 فبراير 2021) [S1]:

- **مدة العمل الأسبوعية العادية خارج الفلاحة:** تُحدد في النشاطات غير الفلاحية مدة شغل عادية قدرها **2288 ساعة في السنة**، أي ما يعادل **44 ساعة في الأسبوع**.  
- **الشرط اليومي عند توزيع المدة السنوية الإجمالية على السنة:** لا يجوز أن تتجاوز مدة العمل العادية **عشر ساعات في اليوم**، مع مراعاة الاستثناءات الواردة في المواد 189 و190 و192.

إذن، العمل العادي خارج الزراعة هو 44 ساعة أسبوعياً، وتوزيع الساعات السنوية يجب ألا يتجاوز عشر ساعات يومياً (مع مراعاة الاستثناءات المذكورة).

Complete:True; stop:eos; emitted:1014; reasoning including closer:836; wall:27.136s.

### Actual selected sources (identical for the budget comparison)

[S1] article 184 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

Canonical SHA256:656eed61645df08fffbdac4a66c1af74be668852889607dadb9256f5505e4f07

[S2] article 184 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

Canonical SHA256:14a93bed17a5c8e8ec416f8014c5c809812aac415ecb87847d24b4f4111f5c00

## NR12 (ar)

كم تبلغ مدة الشغل السنوية في الفلاحة ومن يحدد مددها اليومية؟

###4096 actual final

**خلاصة:**  
مدة الشغل السنوية في النشاطات الفلاحية (الفلاحة) هي **2496 ساعة في السنة** [S3]. أما مدد اليوميات اليومية لهذه المدة فهي تُحدد **السلطة الحكومية المختصة** بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلاً [S3].

**شرح موجز:**  
- المادة 184 في الفلاحية تنص على أن مدة الشغل العادية في النشاطات الفلاحية هي 2496 ساعة سنوياً.  
- تُجزأ هذه الساعات على فترات وفق **مدد يومية**، وتكلفها السلطة الحكومية المختصة، مع استشارة المنظمات المهنية والمنظمات النقابية للأجراء الأكثر تمثيلاً لتحديد هذه المدد اليومية.

Complete:True; stop:eos; emitted:1838; reasoning including closer:1665; wall:49.527s; reused:False.

Citation-format contract:OUTPUT_REJECTED / uncited_paragraph; quantity reasons:['reference_not_in_cited_units'].

Assistant source review: Same completed answer as2048.2496/year and daily-hours competent authority AFTER representative employer/union consultation correct despite irrelevant231context. Extra scheduling comment omits crop-needs detail; consistently treated as nonmaterial for this requested scope, with independent review left open. Citation FORMAT fails.

###2048 actual baseline

**خلاصة:**  
مدة الشغل السنوية في النشاطات الفلاحية (الفلاحة) هي **2496 ساعة في السنة** [S3]. أما مدد اليوميات اليومية لهذه المدة فهي تُحدد **السلطة الحكومية المختصة** بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلاً [S3].

**شرح موجز:**  
- المادة 184 في الفلاحية تنص على أن مدة الشغل العادية في النشاطات الفلاحية هي 2496 ساعة سنوياً.  
- تُجزأ هذه الساعات على فترات وفق **مدد يومية**، وتكلفها السلطة الحكومية المختصة، مع استشارة المنظمات المهنية والمنظمات النقابية للأجراء الأكثر تمثيلاً لتحديد هذه المدد اليومية.

Complete:True; stop:eos; emitted:1838; reasoning including closer:1665; wall:46.217s.

### Actual selected sources (identical for the budget comparison)

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA256:8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7

[S2] article 184 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

Canonical SHA256:656eed61645df08fffbdac4a66c1af74be668852889607dadb9256f5505e4f07

[S3] article 184 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

Canonical SHA256:14a93bed17a5c8e8ec416f8014c5c809812aac415ecb87847d24b4f4111f5c00

## NR14 (ar)

كم يوما من العطلة السنوية يستحق عن كل شهر أجير أتم الثامنة عشرة وقضى سبعة أشهر متصلة في نفس المقاولة؟

###4096 actual final

بناءً على المادة 231 في مدونة الشغل (المستند S1): يستحق كل أجير الذي قضى **ستة أشهر متصلة** من الشغل في نفس المقاولة عطلة سنوية مؤدى عنها، وتحدد مدتها كالتالي:

- **يوم ونصف يوم** من أيام الشغل الفعلي عن كل شهر من الشغل.  
- ويُضاف **يومان** فقط للأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

بما أن الجهة **أتم الثامنة عشرة** (أي تجاوز عمرها العشرين) وقضى **سبعة أشهر متصلة** في نفس المقاولة، فإن شرط ستة أشهر متصلة متحقق، وعمره فوق الحد المطلوب. لذلك، بالنسبة لكل شهر من شغله يستحق:

> **يوم ونصف يوم (1.5 يوم)** من أيام الشغل الفعلي.

[S1]

Complete:True; stop:eos; emitted:3136; reasoning including closer:2949; wall:85.888s; reused:True.

Citation-format contract:OUTPUT_REJECTED / uncited_paragraph; quantity reasons:['reference_not_in_cited_units', 'quantity_not_supported_with_unit_or_user_attribution', 'quantity_not_supported_with_unit_or_user_attribution', 'quantity_not_supported_with_unit_or_user_attribution'].

Assistant source review: Completed natural reasoning still changes18years to over20 and returns1.5days, although THIS Arabic source includes age18 in2day category. Source is present; not caused by missing retrieval. Also describes2days as an addition instead of alternative rate. Format/provenance checks fail.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:47.814s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA256:8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7

## NR16 (ar)

ما أجل تقادم المطالبة بالتعويض عن العطلة السنوية؟

###4096 actual final

بناءً على المصدر **S1** (مدونة الشغل - صيغة محينة بتاريخ 9 فبراير 2021، المادة 231، الصفحات 69-69 – العطلة السنوية المؤدى عنها):

- يستحق كل أجير ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، ويُمنح له عطلة سنوية مؤدى عنها.
- مدة العطلة السنوية تحدد كالتالي:
  - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر (للجميع).
  - يومان من أيام الشغل الفعلي عن كل شهر فيما يتعلق بالأجراء الذين لا يتجاوزون سنهم الثامنة عشرة، ما لم يتضمن عقد الشغل أو اتفاقية الشغل الجماعية أو النظام الداخلي أو العرف مقتضيات أكثر فائدة.

**أما بخصوص موعد انتهاء تقادم المطالبة بالتعويض عن العطلة السنوية:**  
المصدر **S1** لا يذكر أي حد أو فترة زمنية محددة لإقرار أو انتهاء المطالبة. لذا، لا يمكن تحديد تاريخ أو مدة تقادم المطالبة من المعلومات المقدمة.

Complete:True; stop:eos; emitted:3585; reasoning including closer:3356; wall:88.016s; reused:False.

Citation-format contract:OUTPUT_REJECTED / missing_or_unknown_citation; quantity reasons:['reference_not_in_cited_units', 'quantity_not_supported_with_unit_or_user_attribution'].

Assistant source review: Correctly says the excerpt gives no limitation period and cannot determine it; no fabricated deadline. Extra unasked leave summary malformedly turns six months of qualifying service into an entitlement statement. Thus unsupported handling passes, strict whole-answer quality does not. No bracketed source citations; FORMAT fails.

###2048 actual baseline

[No separable completed final]

Complete:False; stop:limit; emitted:2048; reasoning including closer:None; wall:52.330s.

UNFINISHED baseline, not a completed answer.

### Actual selected sources (identical for the budget comparison)

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA256:8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7
