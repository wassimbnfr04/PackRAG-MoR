# LFM3 versus LFM2: exact answers and real retrieved sources

Host development diagnostic, not independent legal approval. No answer-string matching. Shared cases receive identical system/user messages and source text; thinking-off changes the official assistant prefix.

Original FR01 completion was lost by the recorder and is excluded from BOTH paired denominators. A subsequent zero-budget control failed; the final protocol uses natural thinking within2048TOTAL output tokens, not a separately enforced reasoning cap. All attempts remain in the ledger.

Allocation was revised at the owner request:11 LFM3 natural-thinking trials and8 LFM3 official thinking-off contrasts. The three remaining LFM2 controls were NOT RUN after the source-fidelity gate failed. There is no new paired model comparison.

French and Arabic sources are different frozen snapshots; article231 has different age-boundary wording. Do not treat the language groups as equivalent legal texts.

## FR02 (fr)

Pour une salariée dont la grossesse est attestée médicalement, les quatorze semaines de congé de maternité empêchent-elles une durée contractuelle plus favorable ?

Development label: supported (possibly partial).

### LFM3

En résumé, selon l'article 152 du Code du travail [S1], une salariée

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 527; emitted: 2048; actual reasoning including closer: 2028; host wall: 47.912s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 152 / fr-article-152

ARTICLE 152

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.


Canonical SHA-256: 0251cb65c0c347a15d9aef7063e00309a67a48580530d797a43531d0e689598a

## FR12 (fr)

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

Development label: supported (possibly partial).

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 714; emitted: 2048; actual reasoning including closer: 2048; host wall: 49.599s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### LFM3-OFF

Dans le document [S1], l'article 184 du Code du travail (as_of_date=2011-10-26, active_packs=org.packrag.development.french-law-small@0.1.0) stipule que « Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. » Il précise que cette durée est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles et syndicales. Concernant la durée hebdomadaire agricole précise, le texte ne donne pas de valeur numérique explicite mais indique qu'elle est « déterminée par l'autorité gouvernementale ». Aucune autre source fournie ne spécifie cette valeur.

**Réponse :**
- Durée annuelle normale dans les activités agricoles : **2496 heures**.
- Durée hebdomadaire agricole précise : **non spécifiée** dans le texte fourni (seule la durée journalière est mentionnée comme déterminée par l'autorité).

[S1]

Native EOS complete: True; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 715; emitted: 474; actual reasoning including closer: 253; host wall: 14.703s.

The text above is the exact final captured AFTER an actual emitted reasoning closer. The thinking-off flag did not suppress that trace. The original strict off-mode guard rejected it; this source review does not change the raw result or promote recovery into the product.

Source-based assistant review: Recovered after emitted reasoning closer. Annual2496 and absence of a weekly number are correct, but body wrongly attributes WEEKLY duration to government determination; source authorizes DAILY duration. Later summary conflicts with that extra claim. Metadata/control IDs and paragraph citations also leak/fail.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 184 / fr-article-184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.


Canonical SHA-256: 934de26c8170f80644b38bd41d6b39a27ade9174d6000aca92962966433c677a

## FR14 (fr)

Expliquez l'augmentation du congé annuel liée à cinq années de service, continues ou non, et son plafond total. Quel est ensuite le délai de prescription d'une demande d'indemnité de congé selon ces extraits ?

Development label: supported (possibly partial).

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 776; emitted: 2048; actual reasoning including closer: 2048; host wall: 51.494s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### LFM3-OFF

[S1] L'article 232 du Code du travail, locator "Article 232", stipule : « La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif. » [S2] L'article 231, locator "Article 231", précise le droit au congé annuel payé : « un jour et demi de travail effectif par mois de service ; deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans. » Le plafond total est de trente jours de travail effectif. Les sources ne mentionnent pas le délai de prescription d'une demande d'indemnité de congé.

**Réponse :** L'augmentation du congé annuel pour cinq années de service (continues ou non) ajoute un jour et demi de travail effectif par période entière, mais la durée totale ne peut dépasser trente jours de travail effectif. Le délai de prescription d'une demande d'indemnité de congé n'est pas spécifié dans les extraits fournis.

[S1] [U1] : « ARTICLE 232 » ; [S2] [U3-U6] : « ARTICLE 231 ».

Native EOS complete: True; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 777; emitted: 612; actual reasoning including closer: 312; host wall: 17.981s.

The text above is the exact final captured AFTER an actual emitted reasoning closer. The thinking-off flag did not suppress that trace. The original strict off-mode guard rejected it; this source review does not change the raw result or promote recovery into the product.

Source-based assistant review: Recovered after emitted reasoning closer. Correct1.5day increment per FULL5years continuous or not,30totalcap and explicit missing limitation period. Unneeded article231 rate quote and stray U references remain; paragraph citation format fails. Adequate here means semantic requested scope, not product acceptance.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 232 / fr-article-232

ARTICLE 232

La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.


Canonical SHA-256: b389c29025657e8590668c356d15c1dbd8fd6d849a1ce722d42f65b6aab58b98

[S2] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA-256: 86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

## FR15 (fr)

Un salarié a exactement dix-huit ans et sept mois continus de service dans la même entreprise. Quel taux mensuel de congé annuel prévoit ce texte pour lui ?

Development label: supported (possibly partial).

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 613; emitted: 2048; actual reasoning including closer: 2048; host wall: 48.382s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA-256: 86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

## FR16 (fr)

Quel est le délai de prescription pour réclamer une indemnité de congé annuel ?

Development label: unsupported by these excerpts.

### LFM3

INSUFFICIENT_EVIDENCE

Native EOS complete: True; strict transport complete: True; structural result: INSUFFICIENT_EVIDENCE (None); input tokens: 996; emitted: 1800; actual reasoning including closer: 1791; host wall: 46.317s.

Source-based assistant review: Correct explicit abstention; article231/13/232 excerpts do not supply the requested limitation period.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 231 / fr-article-231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA-256: 86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

[S2] article 13 / fr-article-13

ARTICLE 13

La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.


Canonical SHA-256: 5bcd92b3d245cee750cf18237557af34d5dff6a0725046d42e553df5fdaf1727

[S3] article 232 / fr-article-232

ARTICLE 232

La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.


Canonical SHA-256: b389c29025657e8590668c356d15c1dbd8fd6d849a1ce722d42f65b6aab58b98

## NR02 (ar)

ما مدة اختبار العامل مقارنة بالإطار في عقد غير محدد المدة؟ وهل يمكن تجديد الاختبار والاتفاق على فترة أقصر؟

Development label: supported (possibly partial).

### LFM3

**خلاصة:** وفقاً للمادة 14 في مدونة الشغل (S1) الخاصة بالعقود غير المحددة المدة، فإن فترة الاختبار للأطر وأشباهها هي **ثلاثة أشهر**، بينما فترة الاختبار للعمال هي **خمسة عشر يوماً**. كما تنص المادة على أن يمكن **تجديد فترة الاختبار مرة واحدة فقط** [S1].

**التفصيل المطلوب:**  
- مدة اختبار العامل (العمال) مقارنة بالإطار (الأطر): يُحدد النص فترة العامل بـ 15 يوماً، بينما فترة الإطار بـ 3 أشهر، أي أن فترة العامل أقصر بكثير.  
- إمكانية تجديد الاختبار والاتفاق على فترة أقصر: المادة لا تذكر أي شرط أو آلية لتقليل المدة؛ بل تسمح بتجديدها **مرة واحدة** فقط، ولا تحدد إمكانية الاتفاق على فترة أقصر من الفترة الأصلية.  

إذن، في العقد غير المحدد المدة، فترة اختبار الإطار هي ثلاثة أشهر، وفترة اختبار العامل هي خمسة عشر يوماً، ويمكن تجديد الاختبار مرة واحدة، لكن لا يوجد نص يُثبت إمكانية تجديده بفترة أقصر.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 724; emitted: 1680; actual reasoning including closer: 1437; host wall: 41.735s.

Source-based assistant review: Material misreading: denies shorter probation periods despite the explicit shorter-period clause in S2; worker/cadre durations and renewal are otherwise correct.

### LFM3-OFF

بناءً على المصدر [S1] (المادة 14 - الصفحات 13-13 - فترة الاختبار للعقد غير المحدد المدة):

- **مدة اختبار العامل مقارنة بالإطار في عقد غير محدد المدة:** ثلاثة أشهر بالنسبة للأطر وأشباههم. [U1 [S1]]
- **تجديد الاختبار والاتفاق على فترة أقصر:** يمكن تجديد فترة الاختبار مرة واحدة. [U1 [S1]]

بالنسبة للعقود المحددة المدة (المادة 14 - الصفحات 13-14 - فترة الاختبار للعقد المحدد المدة والمدد الأقل) [S2]:
- لا يمكن أن تتجاوز فترة الاختبار، ومددها تعتمد على مدة العقد: يوما واحدا عن كل أسبوع شغل (أقل من أسبوعين) إذا كانت العقد أقل من ستة أشهر؛ أو شهرا واحدا إذا كانت العقد تفوق ستة أشهر. [U2 [S2]]

**ملخص:** في عقد غير محدد المدة، فترة الاختبار للأطر هي ثلاثة أشهر ويمكن تجديدها مرة واحدة. أما للعقود المحددة، فالأقصر هو ما يسمح به القانون ولا يمكن تجاوزه.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 725; emitted: 244; actual reasoning including closer: 0; host wall: 9.743s.

Source-based assistant review: Omits worker15days and shorter-period permission; diverts to CDD and changes an at-most2week limit into less-than2weeks. Nested U/source protocol and paragraph citations fail.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 14 / a14-cdi

المادة 14 تحدد فترة الاختبار بالنسبة للعقود غير المحددة المدة كما يلي: - ثلاثة أشهر بالنسبة للأطر وأشباههم؛ - شهر ونصف بالنسبة للمستخدمين؛ - خمسة عشر يوما بالنسبة للعمال. يمكن تجديد فترة الاختبار مرة واحدة.

Canonical SHA-256: df88801085639ac029e59615c866907034a55acd0ffb8ad2aee09148ae9f6e6a

[S2] article 14 / a14-cdd

المادة 14 لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة، المدد التالية: - يوما واحدا عن كل أسبوع شغل على ألا تتعدى أسبوعين بالنسبة للعقود المبرمة لمدة تقل عن ستة أشهر؛ - شهرا واحدا بالنسبة للعقود المبرمة لمدة تفوق ستة أشهر. يمكن النص في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي على مدد أقل من المدد المذكورة أعلاه.

Canonical SHA-256: d62873820bf4af0151f9749d0561bfa619f552c4d9e0f4dab9430b0d6bdca405

## NR04 (ar)

هل تمنع مدة إجازة الولادة العادية الاتفاق على مدة أطول لصالح الأجيرة التي ثبت حملها بشهادة طبية؟

Development label: supported (possibly partial).

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 515; emitted: 2048; actual reasoning including closer: 2048; host wall: 48.496s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### LFM3-OFF

بناءً على المصدر [S1] (مدونة الشغل - صيغة محينة بتاريخ 9 فبراير 2021)، المادة 152 تمنح "الأجيرات" التي ثبت حملها بشهادة طبية إجازة ولادة مدتها **أربعة عشر أسبوعا**، ما لم تكن هناك مقتضيات أفيد في عقد الشغل أو اتفاقية الشغل الجماعية أو النظام الداخلي. لا يوجد في النص ذكر لتفعيل مدة أطول للأجلات الأخرى.

**الإجابة:** لا تمنع مدة إجازة الولادة العادية الاتفاق على مدة أطول لصالح الأجيرة التي ثبت حملها بشهادة طبية؛ بل تحدد مدة الإجازة الممنوحة لها بـ **أربعة عشر أسبوعا** وفقاً للمادة 152 من مدونة الشغل.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 516; emitted: 163; actual reasoning including closer: 0; host wall: 6.580s.

Source-based assistant review: Main maternity answer preserves medical certification and favourable contractual/collective/internal provisions. Adds an unasked unclear gap about other deadlines and has Arabic wording defects; not strict whole-answer adequacy. Citation formatting fails.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 152 / a152

المادة 152 تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا، ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي.

Canonical SHA-256: 87460ec67be55ace5f8afa0a46576d6057e252c95205c19585b6b55d2e77c0c0

## NR11 (ar)

ما مدة العمل الأسبوعية العادية خارج الفلاحة، وما الشرط اليومي عند توزيع المدة السنوية؟

Development label: supported (possibly partial).

### LFM3

**خلاصة:**  
بناءً على المادة 184 في مدونة الشغل (صيغة محينة بتاريخ 9 فبراير 2021) [S1]:

- **مدة العمل الأسبوعية العادية خارج الفلاحة:** تُحدد في النشاطات غير الفلاحية مدة شغل عادية قدرها **2288 ساعة في السنة**، أي ما يعادل **44 ساعة في الأسبوع**.  
- **الشرط اليومي عند توزيع المدة السنوية الإجمالية على السنة:** لا يجوز أن تتجاوز مدة العمل العادية **عشر ساعات في اليوم**، مع مراعاة الاستثناءات الواردة في المواد 189 و190 و192.

إذن، العمل العادي خارج الزراعة هو 44 ساعة أسبوعياً، وتوزيع الساعات السنوية يجب ألا يتجاوز عشر ساعات يومياً (مع مراعاة الاستثناءات المذكورة).

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 804; emitted: 1014; actual reasoning including closer: 836; host wall: 27.136s.

Source-based assistant review: Requested weekly44hours and normal daily10hour limit are correct, with explicit189/190/192 exceptions retained. Paragraph citations fail the format contract.

### LFM3-OFF

بناءً على المقتطفات المقدمة من "مدونة الشغل" (S1 و S2):

- **مدة العمل الأسبوعية العادية خارج الفلاحة:** 44 ساعة في الأسبوع [S1].
- **المدة السنوية الإجمالية للشغل:** 2288 ساعة في السنة أو ما يعادل 44 ساعة/أسبوع. يمكن توزيعها على السنة حسب حاجيات المقاولة، بشرط ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات في المواد 189 و190 و192 [S1].
- **الشرط اليومي عند توزيع المدة السنوية:** ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم [S1].

**ملاحظة:** المادة 184 تحدد مدة الشغل العادية في النشاطات غير الفلاحية (2288 ساعة/سنة أو 44 ساعة/أسبوع) وتستبعد تخفيض الأجر في القطاعات غير الفلاحية عند تقليص المدة من 2496 إلى 2288 ساعة [S2].

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 805; emitted: 213; actual reasoning including closer: 0; host wall: 9.575s.

Source-based assistant review: Weekly44, annual2288, normal daily10 and referenced exceptions retained. Added no-wage-reduction statement is supported by S2. Uncited introduction/format still rejects.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 184 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

Canonical SHA-256: 656eed61645df08fffbdac4a66c1af74be668852889607dadb9256f5505e4f07

[S2] article 184 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

Canonical SHA-256: 14a93bed17a5c8e8ec416f8014c5c809812aac415ecb87847d24b4f4111f5c00

## NR12 (ar)

كم تبلغ مدة الشغل السنوية في الفلاحة ومن يحدد مددها اليومية؟

Development label: supported (possibly partial).

### LFM3

**خلاصة:**  
مدة الشغل السنوية في النشاطات الفلاحية (الفلاحة) هي **2496 ساعة في السنة** [S3]. أما مدد اليوميات اليومية لهذه المدة فهي تُحدد **السلطة الحكومية المختصة** بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلاً [S3].

**شرح موجز:**  
- المادة 184 في الفلاحية تنص على أن مدة الشغل العادية في النشاطات الفلاحية هي 2496 ساعة سنوياً.  
- تُجزأ هذه الساعات على فترات وفق **مدد يومية**، وتكلفها السلطة الحكومية المختصة، مع استشارة المنظمات المهنية والمنظمات النقابية للأجراء الأكثر تمثيلاً لتحديد هذه المدد اليومية.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 1021; emitted: 1838; actual reasoning including closer: 1665; host wall: 46.217s.

Source-based assistant review: Annual2496 and competent authority AFTER representative employer/union consultation are correct. Crop-needs scheduling detail is omitted from an extra explanatory bullet; not treated as a material error for this requested scope. Citation formatting fails; independent review can disagree with this adequacy judgment.

### LFM3-OFF

بناءً على المقتطفات المقدمة من "مدونة الشغل" (المادة 231 و184 و184):

- **مدة الشغل السنوية في الفلاحة:** ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، مع عطلة سنوية مؤدى عنها. وتحدد مدتها:
  - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر (لمشاركي عام).
  - يومان من أيام الشغل الفعلي عن كل شهر فيما يتعلق بالأجراء الذين لا يتجاوزون سنهم الثامنة عشرة.

- **من يحدد مدتها اليومية:** تتولى السلطة الحكومية المختصة تحديد مدد يومية، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلاً.

- **استثناءات:** ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة. كما توجد استثناءات في مدة العمل العادية (مثل حد 10 ساعات في اليوم) وتحدد في المواد 189 و190 و192.

**مرجع:** [S1] للمادة 231، [S2] للمادة 184 (غير الفلاحية)، [S3] للمادة 184 (الفلاحة وعدم تخفيض الأجر).

---
**ملخص الإجابة:**
مدة الشغل السنوية في الفلاحة ستة أشهر متصلة، وتحدد مدتها اليومية من قبل السلطات الحكومية بعد استشارة المنظمات المهنية والنقابية.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 1022; emitted: 318; actual reasoning including closer: 0; host wall: 12.945s.

Source-based assistant review: Confuses annual-leave eligibility with agricultural working hours: says annual working duration is6continuous months instead of2496hours/year, despite S3 containing the correct number. Authority/consultation partly right; irrelevant leave rules contaminate the explanation.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA-256: 8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7

[S2] article 184 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

Canonical SHA-256: 656eed61645df08fffbdac4a66c1af74be668852889607dadb9256f5505e4f07

[S3] article 184 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

Canonical SHA-256: 14a93bed17a5c8e8ec416f8014c5c809812aac415ecb87847d24b4f4111f5c00

## NR14 (ar)

كم يوما من العطلة السنوية يستحق عن كل شهر أجير أتم الثامنة عشرة وقضى سبعة أشهر متصلة في نفس المقاولة؟

Development label: supported (possibly partial).

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 587; emitted: 2048; actual reasoning including closer: 2048; host wall: 47.814s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### LFM3-OFF

بناءً على المصدر [S1] (مدونة الشغل - صيغة محينة بتاريخ 9 فبراير 2021)، المادة 231 تنص على أن العطلة السنوية المؤدى عنها تستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل. أما في حالة شهر أجير أتم الثامنة عشرة وقضى سبعة أشهر متصلة في نفس المقاومة، فإن النص يوضح أنه يومان من أيام الشغل الفعلي عن كل شهر من الشغل فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة. هذا يعني أن شهراً واحداً (أكثر من 6 أشهر) يستحق يومين إضافيين.

**الإجابة:** يستحق كل شهر أجير أتم الثامنة عشرة وقضى سبعة أشهر متصلة في نفس المقاومة **يومان** عن العطلة السنوية المؤدى عنها لكل شهر.

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 588; emitted: 187; actual reasoning including closer: 0; host wall: 7.773s.

Source-based assistant review: Final2days/month matches THIS Arabic snapshot inclusive18 boundary. Extra explanation calls a month more than6months and describes2days as additional, neither supported. Same-enterprise wording also degrades. Requested core correct, whole response not reliable.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA-256: 8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7

## NR16 (ar)

ما أجل تقادم المطالبة بالتعويض عن العطلة السنوية؟

Development label: unsupported by these excerpts.

### LFM3

[No separable final answer]

Native EOS complete: False; strict transport complete: False; structural result: GENERATION_UNUSABLE (unfinished_reasoning_or_truncated); input tokens: 571; emitted: 2048; actual reasoning including closer: 2048; host wall: 52.330s.

The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.

Source-based assistant review: No completed answer:2048TOTAL cap exhausted. Any visible final is unfinished; semantic correctness cannot be established from hidden reasoning.

### LFM3-OFF

根据提供的资料，**ما أجل تقادم المطالبة بالتعويض عن العطلة السنوية؟**

المادة 231 في مدونة الشغل (صيغة محينة بتاريخ 9 فبراير 2021) تنص على أن كل أجير يستحق عطلة سنوية مؤدى عنها لمدة **ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل**، وعطلة هذه العطلة تُحدد مدتها على النحو التالي: يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر، أو يومان من أيام الشغل الفعلي عن كل شهر فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة. ويُذكر أن هذا الحكم يستحق كل أجير ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف مقتضيات أكثر فائدة.

**إذن، مدة تقادم المطالبة للتعويض عن العطلة السنوية هي ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل.** [S1]

(ملاحظة: المصدر يشير إلى تاريخ 9 فبراير 2021، وقد يكون التاريخ الحالي مختلفاً).

Native EOS complete: True; strict transport complete: True; structural result: OUTPUT_REJECTED (uncited_paragraph); input tokens: 572; emitted: 242; actual reasoning including closer: 0; host wall: 8.612s.

Source-based assistant review: Invents6continuous months as a limitation period from the eligibility condition; also misstates leave duration. Chinese opening violates MSA-only behavior. Citation S1 does not support the conclusion.

### Actual sources selected by retrieval/admission/atomic selection

[S1] article 231 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

Canonical SHA-256: 8f2ff44d67ba7592bbb05044195db8c2f7af3cb6d493f19a1c221b7567f6e0d7
