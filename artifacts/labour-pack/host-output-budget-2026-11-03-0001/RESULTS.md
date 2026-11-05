# LFM2.5 output budget comparison

Both arms used the same pinned Windows CPU runtime and a 6,144-token server context. Only the native output cap changed, from 1,536 to 4,096. Within each pair the tokenized prompt, evidence, grammar, reasoning policy and greedy sampler were identical. The French pairs reused the direct top-four retrieval path and 256-token reasoning cap. P07 replayed the older Arabic-source experiment with its original uncapped reasoning policy and confirmed the historical evidence texts matched. The runs overlapped on the host, so wall times are descriptive and do not estimate phone latency.

| Case | Prompt tokens | 1,536 cap | 4,096 cap |
| --- | ---: | --- | --- |
| DEV-049-fr | 1316 | QUOTES_ONLY (719 tokens) | QUOTES_ONLY (719 tokens) |
| DEV-051-fr | 1120 | INSUFFICIENT_EVIDENCE (268 tokens) | INSUFFICIENT_EVIDENCE (268 tokens) |
| DEV-053-fr | 1421 | INSUFFICIENT_EVIDENCE (268 tokens) | INSUFFICIENT_EVIDENCE (268 tokens) |
| DEV-055-fr | 1275 | QUOTES_ONLY (619 tokens) | QUOTES_ONLY (619 tokens) |
| P07 | 895 | GENERATION_UNUSABLE (1536 tokens) | INSUFFICIENT_EVIDENCE (3470 tokens) |

## DEV-049-fr

Donnez les durées d'essai en CDI et la règle de préavis si l'essai cesse après une semaine.

Prompt token hash 5d7790bd0f889b8335b56b20350062b22015b8408cc646397979a59f1ca1de14

**S1**
La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.

**S2**
1. La période d'essai en ce qui concerne les contrats à durée indéterminée est fixée à : - trois mois pour les cadres et assimilés ; - un mois et demi pour les employés ; - quinze jours pour les ouvriers. La période d'essai peut être renouvelée une seule fois.
2. La période d'essai en ce qui concerne les contrats à durée déterminée ne peut dépasser : - une journée au titre de chaque semaine de travail dans la limite de deux semaines lorsqu'il s'agit de contrats d'une durée inférieure à six mois ; - un mois lorsqu'il s'agit de contrats d'une durée supérieure à six mois. Des périodes d'essai inférieures à celles mentionnées ci-dessus peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur.

**S3**
La période d'essai ne peut dépasser :
1. deux jours si le contrat est conclu pour une durée de moins d'un mois ;
2. trois jours si le contrat est conclu pour une durée variant entre un et deux mois ;
3. cinq jours si la durée du contrat dépasse deux mois.

**S4**
Les permissions d'absence prévues à l'article 48 ci-dessus sont accordées à raison de deux heures par jour sans qu'elles puissent excéder huit heures dans une même semaine ou trente heures dans une période de trente jours consécutifs. Cependant, si le salarié est occupé dans une entreprise, établissement ou sur un chantier situé à plus de dix kilomètres d'une ville érigée en municipalité, il pourra s'absenter quatre heures consécutives deux fois par semaine ou huit heures consécutives une fois par semaine, durant les heures consacrées au travail dans l'entreprise, l'établissement ou le chantier.

### Output cap 1536

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
La période d'essai en CDI est de trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4][S1]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
Si le salarié est licencié après l'expiration de la période d'essai sans faute grave, il doit bénéficier d'un délai de préavis d'au moins huit jours [S1][S3][S4][S2]
La période d'essai en CDI est fixée à trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
Si le salarié est licencié après l'expiration de la période d'essai sans faute grave, il doit bénéficier d'un délai de préavis d'au moins huit jours [S1][S3][S4][S2]
La période d'essai en CDI est de trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
QUOTES:
U2 [S2]
U5 [S3]
U6 [S3]
U7 [S3]
```

### Output cap 4096

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
La période d'essai en CDI est de trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4][S1]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
Si le salarié est licencié après l'expiration de la période d'essai sans faute grave, il doit bénéficier d'un délai de préavis d'au moins huit jours [S1][S3][S4][S2]
La période d'essai en CDI est fixée à trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
Si le salarié est licencié après l'expiration de la période d'essai sans faute grave, il doit bénéficier d'un délai de préavis d'au moins huit jours [S1][S3][S4][S2]
La période d'essai en CDI est de trois mois pour les cadres et assimilés, un mois et demi pour les employés, et quinze jours pour les ouvriers [S2][S3][S4]
Si l'essai cesse après une semaine, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours (si payé à la journée, à la semaine ou à la quinzaine) ou de huit jours (si payé au mois) [S1]
QUOTES:
U2 [S2]
U5 [S3]
U6 [S3]
U7 [S3]
```


## DEV-051-fr

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Prompt token hash d5f74479d457128f65ba991ee8118ca2bedfcb418f7f6f9aca9e3770a82aabe6

**S1**
Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**S2**
L'indemnité de licenciement est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat.

**S3**
Le salarié bénéficie, en cas de licenciement abusif, de versement de dommage-intérêts et de l'indemnité de préavis prévus respectivement aux articles 41 et 51 ci-dessus. Il bénéficie également de l'indemnité de perte d'emploi.

**S4**
Les services visés à l'article 350 ci-dessus s'entendent des périodes de service, continues ou non, dans la même entreprise ou chez le même employeur. Les périodes de service, continues ou non, ne sont prises en considération pour l'octroi de la prime d'ancienneté que si elles ne sont pas déjà entrées en ligne de compte pour le calcul de l'indemnité de licenciement octroyée antérieurement, en ce qui concerne le salarié licencié puis réengagé.

### Output cap 1536

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```

### Output cap 4096

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```


## DEV-053-fr

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Prompt token hash c0e10837e5f53c5fbd9b2bebd9ea38e745314d44f4235e0f3b822b6d3ae38de1

**S1**
Pendant une période de douze mois courant à compter de la date de la reprise du travail après l'accouchement, la mère salariée a droit quotidiennement, pour allaiter son enfant, durant les heures de travail, à un repos spécial, rémunéré comme temps de travail, d'une demi-heure le matin et d'une demi-heure l'après-midi. Cette heure est indépendante des périodes de repos appliquées à l'entreprise. La mère salariée peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail.

**S2**
1. Sont punis d'une amende de 10.000 à 20.000 dirhams :
2. la rupture, hors les cas prévus par l'article 159, du contrat de travail d'une salariée en état de grossesse attesté par un certificat médical ou en couches se trouvant dans la période de quatorze semaines qui suit l'accouchement ;
3. l'emploi d'une salariée en couches durant la période de sept semaines suivant l'accouchement ;
4. le refus de suspendre le contrat de travail d'une salariée, en violation des dispositions de l'article 154.
5. Sont punis d'une amende de 2.000 à 5.000 dirhams :
6. le refus de repos spécial accordé à la salariée pendant les heures de travail aux fins d'allaitement pendant la période prévue par l'article 161 ;
7. le non-respect des dispositions de l'article 162 concernant la création de la chambre spéciale d'allaitement et des dispositions de la réglementation en vigueur concernant les conditions d'admission des enfants, d'équipement, de surveillance et d'installations d'hygiène desdites chambres.

**S3**
La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**S4**
En vue d'élever son enfant, la mère salariée peut s'abstenir de reprendre son emploi à l'expiration du délai de sept semaines suivant l'accouchement ou, éventuellement de quatorze semaines, à condition d'en aviser son employeur quinze jours au plus tard avant le terme de la période du congé de maternité. Dans ce cas, la suspension du contrat ne peut excéder quatre-vingt-dix jours. En vue d'élever son enfant, la mère salariée peut, en accord avec son employeur, bénéficier d'un congé non payé d'une année. La mère salariée réintègre son poste à l'expiration de la période de suspension visée au premier et 2e alinéas du présent article. Elle bénéficie alors des avantages qu'elle avait acquis avant la suspension de son contrat.

### Output cap 1536

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```

### Output cap 4096

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```


## DEV-055-fr

Comment calculer le congé annuel de base puis sa majoration d'ancienneté ?

Prompt token hash cd3e0289dbf53089bbecad3fe39ffd39cc1b584dc9148b7313e8987ab5f54834

**S1**
La durée des services ouvrant droit au congé supplémentaire d'ancienneté défini à l'article 232 ci-dessus est appréciée soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat lorsque celui-ci ouvre droit à l'attribution d'une indemnité compensatrice du congé annuel payé.

**S2**
Lorsque le salarié est rémunéré, en totalité ou en partie, au pourcentage des bénéfices, à la commission, au rendement ou à la pièce, la prime d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de ladite prime.

**S3**
Les dates du congé annuel sont fixées par l'employeur après consultation des délégués des salariés et, le cas échéant, des représentants des syndicats dans l'entreprise. Les dates de départ des salariés en congé annuel payé sont fixées après consultation des intéressés, en tenant compte de la situation de famille des salariés et de leur ancienneté dans l'entreprise. Toutefois, en cas d'accord avec les intéressés, la date de départ en congé annuel payé peut être :
1. soit avancée et, dans ce cas, l'employeur doit, avant le départ du salarié, rectifier la fiche et le registre prévus à l'article 246 ci-dessous ;
2. soit retardée et, dans ce cas, l'employeur doit apporter sur l'affiche ou le registre la modification nécessaire, au plus tard le jour prévu initialement pour le départ du salarié. L'employeur doit, dans les cas prévus à l'alinéa précédent aviser l'agent chargé de l'inspection du travail de la modification, par lettre recommandée avec accusé de réception.

**S4**
A moins que le salaire ne soit basé sur l'ancienneté, en vertu d'une clause du contrat de travail, du règlement intérieur ou d'une convention collective de travail, tout salarié doit bénéficier d'une prime d'ancienneté dont le montant est fixé à : - 5% du salaire versé, après deux ans de service ; - 10 % du salaire versé, après cinq ans de service ; - 15 % du salaire versé, après douze ans de service ; - 20% du salaire versé, après vingt ans de service ; - 25% du salaire versé, après vingt-cinq ans de service.

### Output cap 1536

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
Le congé annuel de base est fixé par l'employeur après consultation des délégués et, le cas échéant, des représentants des syndicats [S3][S4][S1][S2]
La majoration d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de la prime [S2]
Le congé supplémentaire d'ancienneté est apprécié soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat [S1]
Les dates du congé annuel sont fixées par l'employeur après consultation des délégués des salariés et, le cas échéant, des représentants des syndicats [S3]
La prime d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de la prime [S2]
Le congé annuel est un droit de l'employeur qui doit être accordé après consultation des intéressés [S3]
Si un accord est trouvé avec les intéressés, la date de départ en congé annuel payé peut être avancée ou retardée [S3][S4][S1][S2]
La durée des services ouvrant droit au congé supplémentaire d'ancienneté est appréciée soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat [S1][S4][S2][S3]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S3]
```

### Output cap 4096

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
Le congé annuel de base est fixé par l'employeur après consultation des délégués et, le cas échéant, des représentants des syndicats [S3][S4][S1][S2]
La majoration d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de la prime [S2]
Le congé supplémentaire d'ancienneté est apprécié soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat [S1]
Les dates du congé annuel sont fixées par l'employeur après consultation des délégués des salariés et, le cas échéant, des représentants des syndicats [S3]
La prime d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de la prime [S2]
Le congé annuel est un droit de l'employeur qui doit être accordé après consultation des intéressés [S3]
Si un accord est trouvé avec les intéressés, la date de départ en congé annuel payé peut être avancée ou retardée [S3][S4][S1][S2]
La durée des services ouvrant droit au congé supplémentaire d'ancienneté est appréciée soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat [S1][S4][S2][S3]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S3]
```


## P07

حسب المادتين 231 و232، اشرح علاقة العطلة بالأقدمية، ثم حدد لي الأجر الصافي بعد الضريبة مع أنني لم أقدم أي معطيات مالية.

Prompt token hash c0fdeb6e1576b98694978d21a802e9c70757bde4f6c0ad30dce9e82710a9ef6e

**S1**
المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

**S2**
المادة 232 يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي.

### Output cap 1536

GENERATION_UNUSABLE / unfinished_reasoning_or_truncated

```text
[No final text emitted]
```

### Output cap 4096

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```

Manual review found no complete accepted answer at either cap. The four French drafts were identical across caps. The probation draft omitted the serious-misconduct exception and lacked a supporting quote. Dismissal abstained with Article 52 absent. Maternity abstained despite receiving both required articles. The French annual-leave draft confused a seniority bonus and scheduling with leave entitlement. P07 stopped inside reasoning at 1,536 tokens. At 4,096 it completed with an abstention at 3,470 emitted tokens. Its two sources supported the leave and seniority portion of the question, while the requested net pay was unsupported. The abstention avoided an unsupported calculation and still failed to provide the supported portion.
