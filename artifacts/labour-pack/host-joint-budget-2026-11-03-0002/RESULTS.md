# Evidence and reasoning budget experiment

Two seen compound questions from the frozen French development set. The host used pinned LFM2.5, Granite and automatic retrieval. For each evidence set, the reasoning cap was the only changed request field. The total generation cap was 1,536 and the server context was 6,144. The harness bypassed admission and used retrieval rank order. Top four had a 1,536 prefill and 1,200 evidence ceiling. Top six had a 2,560 prefill and 2,100 evidence ceiling. All prompt lengths include the template and instructions. The reasoning count includes the closing token. Final counts include the terminal token when returned by the runtime.

| Case | Chunks | Prompt / evidence | Required articles present | Reasoning cap | Actual reasoning / emitted | Validator | Host model seconds |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: |
| DEV-051-fr | 4 | 1128 / 720 | [53] | 256 | 257 / 268 | INSUFFICIENT_EVIDENCE | 26.8 |
| DEV-051-fr | 4 | 1128 / 720 | [53] | 512 | 513 / 814 | ANSWER_ACCEPTED | 48.9 |
| DEV-051-fr | 4 | 1128 / 720 | [53] | 1024 | 955 / 1191 | ANSWER_ACCEPTED | 61.0 |
| DEV-051-fr | 6 | 1814 / 1406 | [52, 53] | 256 | 257 / 591 | QUOTES_ONLY | 54.2 |
| DEV-051-fr | 6 | 1814 / 1406 | [52, 53] | 512 | 513 / 941 | QUOTES_ONLY | 73.4 |
| DEV-051-fr | 6 | 1814 / 1406 | [52, 53] | 1024 | 660 / 929 | ANSWER_ACCEPTED | 74.8 |
| DEV-053-fr | 4 | 1429 / 1029 | [152, 161] | 256 | 257 / 268 | INSUFFICIENT_EVIDENCE | 31.7 |
| DEV-053-fr | 4 | 1429 / 1029 | [152, 161] | 512 | 447 / 810 | QUOTES_ONLY | 55.2 |
| DEV-053-fr | 4 | 1429 / 1029 | [152, 161] | 1024 | 447 / 810 | QUOTES_ONLY | 56.9 |
| DEV-053-fr | 6 | 1919 / 1519 | [152, 161] | 256 | 257 / 606 | QUOTES_ONLY | 56.0 |
| DEV-053-fr | 6 | 1919 / 1519 | [152, 161] | 512 | 430 / 796 | QUOTES_ONLY | 62.6 |
| DEV-053-fr | 6 | 1919 / 1519 | [152, 161] | 1024 | 430 / 796 | QUOTES_ONLY | 62.2 |

## DEV-051-fr with 4 chunks

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Required articles [52, 53]. Retrieved articles [53, 55, 59, 351].

**S1**
Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**S2**
L'indemnité de licenciement est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat.

**S3**
Le salarié bénéficie, en cas de licenciement abusif, de versement de dommage-intérêts et de l'indemnité de préavis prévus respectivement aux articles 41 et 51 ci-dessus. Il bénéficie également de l'indemnité de perte d'emploi.

**S4**
Les services visés à l'article 350 ci-dessus s'entendent des périodes de service, continues ou non, dans la même entreprise ou chez le même employeur. Les périodes de service, continues ou non, ne sont prises en considération pour l'octroi de la prime d'ancienneté que si elles ne sont pas déjà entrées en ligne de compte pour le calcul de l'indemnité de licenciement octroyée antérieurement, en ce qui concerne le salarié licencié puis réengagé.


### Reasoning cap 256

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```

### Reasoning cap 512

ANSWER_ACCEPTED / None

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est basée sur le nombre d'années ou de fractions d'année de travail effectif. [S1]
Les tranches du barème sont les suivantes ; 96 heures de salaire pour les cinq premières années d'ancienneté. [S1]
Pour la période allant de 6 à 10 ans, le barème s'élève à 144 heures de salaire. [S1]
Pour la période allant de 11 à 15 ans, le barème atteint 192 heures de salaire. [S1]
Pour une ancienneté dépassant 15 ans, le barème s'élève à 240 heures de salaire. [S1]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat. [S2]
En cas de licenciement abusif, le salarié bénéficie de l'indemnité de préavis et de dommages-intérêts. [S3]
Les périodes de service ne sont pas prises en compte pour le calcul de l'indemnité de licenciement. [S4][S1][S2][S3]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

### Reasoning cap 1024

ANSWER_ACCEPTED / None

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est basée sur le nombre d'années de travail effectif. [S1][S2][S3][S4]
Les tranches du barème sont les suivantes ; 96 heures de salaire pour les cinq premières années d'ancienneté [S1][S2]
144 heures de salaire pour la période allant de 6 à 10 ans [S1][S2]
192 heures de salaire pour la période allant de 11 à 15 ans [S1][S2]
240 heures de salaire pour l'ancienneté dépassant 15 ans [S1][S2]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat [S2][S3][S4][S1]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-051-fr with 6 chunks

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Required articles [52, 53]. Retrieved articles [53, 55, 59, 351, 52, 78].

**S1**
Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**S2**
L'indemnité de licenciement est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat.

**S3**
Le salarié bénéficie, en cas de licenciement abusif, de versement de dommage-intérêts et de l'indemnité de préavis prévus respectivement aux articles 41 et 51 ci-dessus. Il bénéficie également de l'indemnité de perte d'emploi.

**S4**
Les services visés à l'article 350 ci-dessus s'entendent des périodes de service, continues ou non, dans la même entreprise ou chez le même employeur. Les périodes de service, continues ou non, ne sont prises en considération pour l'octroi de la prime d'ancienneté que si elles ne sont pas déjà entrées en ligne de compte pour le calcul de l'indemnité de licenciement octroyée antérieurement, en ce qui concerne le salarié licencié puis réengagé.

**S5**
Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité, en cas de licenciement après six mois de travail dans la même entreprise quels que soient le mode de rémunération et la périodicité du paiement du salaire.

**S6**
Sont punis d'une amende de 300 à 500 dirhams :
1. le non-respect des dispositions relatives au préavis prévues aux articles 43 et 51 ci-dessus ;
2. le refus d'octroyer les permissions d'absence prévues à l'article 48 ci-dessus ou la durée des périodes d'absences inférieure à celles prescrites par ledit article ;
3. le défaut de paiement de l'indemnité de licenciement prévue à l'article 52 ci-dessus ;
4. la non application de l'article 53 ci-dessus pour le calcul de l'indemnité de licenciement ;
5. la non application de la majoration de l'indemnité de licenciement due aux délégués des salariés et représentants syndicaux dans l'entreprise prévue à l'article 58 ci-dessus ;
6. le défaut de mise à la disposition du salarié du certificat de travail prévu à l'article 72 ci-dessus ou le défaut de mention dans le certificat de l'une des indications prescrites par ledit article ou le défaut de délivrance dudit certificat dans le délai fixé audit article. L'amende est appliquée autant de fois qu'il y a de salariés à l'égard desquels les dispositions desdits articles n'ont pas été observées, sans toutefois que le total des amendes dépasse le montant de 20.000 dirhams. Est puni d'une amende de 2.000 à 5.000 dirhams le non-respect de la priorité de réembauchage prévue au dernier alinéa de l'article 71 ci- dessus ; Est punie d'une amende de 10.000 à 20.000 dirhams l'inobservation des dispositions des articles 66, 67 et 69 ci-dessus. d'industrie


### Reasoning cap 256

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est d'avoir travaillé au moins six mois dans la même entreprise [S5][S1][S2][S3]
Les tranches du barème sont les suivantes ; 96 heures de salaire pour les cinq premières années d'ancienneté [S1]
144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans [S1]
192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans [S1]
240 heures de salaire pour la période d'ancienneté dépassant 15 ans [S1]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat [S2][S1][S3][S5]
Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité, en cas de licenciement après six mois de travail dans la même entreprise [S5][S1][S2][S3]
Le salarié bénéficie, en cas de licenciement abusif, de versement de dommage-intérêts et de l'indemnité de préavis [S3][S1][S2][S5]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

### Reasoning cap 512

QUOTES_ONLY / numeric_not_in_cited_units

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est basée sur le nombre d'années ou de fractions d'année de travail effectif (S1). [S1][S2][S5][S3]
Les tranches du barème sont les suivantes - 96 heures de salaire pour les cinq premières années d'ancienneté ; 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; 240 heures de salaire pour la période d'ancienneté dépassant 15 ans . [S1][S5][S3][S2]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat . [S2][S1][S5][S3]
Le licenciement après six mois de travail dans la même entreprise donne droit à l'indemnité de licenciement pour les salariés liés par un contrat de travail à durée indéterminée . [S5][S3][S1][S2]
INSUFFICIENT_EVIDENCE - Wait, I need to reconsider. [S1][S2][S3][S4]
Actually, looking more carefully, the evidence is sufficient to answer the question. [S1][S2][S3][S5]
ANSWER requires 1-8 short sentence lines ending in citations. [S1][S2][S3][S5]
Let me format properly with QUOTES section too. [S1][S2][S3][S5]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U5 [S5]
```

### Reasoning cap 1024

ANSWER_ACCEPTED / None

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est basée sur le nombre d'années de travail effectif. [S1][S5][S2]
Les tranches du barème sont les suivantes ; 96 heures de salaire pour les cinq premières années d'ancienneté, 144 heures pour la période allant de 6 à 10 ans, 192 heures pour la période allant de 11 à 15 ans, et 240 heures pour l'ancienneté dépassant 15 ans. [S1]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat. [S2]
Le licenciement après six mois de travail dans la même entreprise donne droit à l'indemnité de licenciement pour les salariés liés par un contrat de travail à durée indéterminée. [S5]
SOURCE IDs to cite in QUOTES section will be added after ANSWER. [S1][S2][S5][S3]
QUOTES:
U1 [S1]
U2 [S2]
U5 [S5]
U3 [S3]
```

## DEV-053-fr with 4 chunks

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Required articles [152, 161]. Retrieved articles [161, 165, 152, 156].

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


### Reasoning cap 256

INSUFFICIENT_EVIDENCE / None

```text
INSUFFICIENT_EVIDENCE
```

### Reasoning cap 512

QUOTES_ONLY / numeric_not_in_cited_units

```text
ANSWER:
Le congé de maternité est de quatorze semaines [S3][S4][S1][S2]
Le repos d'allaitement après le retour au travail consiste en une demi-heure le matin et une demi-heure l'après-midi, quotidiennement pendant les heures de travail, pendant une période de douze mois [S1][S2][S4][S3]
Le repos d'allaitement est indépendant des périodes de repos appliquées à l'entreprise [S1][S2][S4][S3]
La mère peut bénéficier de ce repos spécial rémunéré comme temps de travail [S1][S2][S4][S3]
En cas de suspension du contrat de travail, elle peut réintégrer son poste à l'expiration de la période de suspension [S4][S3][S2][S1]
Le congé de maternité peut être prolongé jusqu'à quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective ou le règlement intérieur [S3][S4][S2][S1]
Le repos d'allaitement est garanti pendant les douze mois suivant la reprise du travail [S1][S2][S4][S3]
Le refus de ce repos spécial est puni d'une amende de 2.000 à 5.000 dirhams [S2][S1][S4][S3]
QUOTES:
U9 [S3]
U1 [S1]
U7 [S2]
U10 [S4]
```

### Reasoning cap 1024

QUOTES_ONLY / numeric_not_in_cited_units

```text
ANSWER:
Le congé de maternité est de quatorze semaines [S3][S4][S1][S2]
Le repos d'allaitement après le retour au travail consiste en une demi-heure le matin et une demi-heure l'après-midi, quotidiennement pendant les heures de travail, pendant une période de douze mois [S1][S2][S4][S3]
Le repos d'allaitement est indépendant des périodes de repos appliquées à l'entreprise [S1][S2][S4][S3]
La mère peut bénéficier de ce repos spécial rémunéré comme temps de travail [S1][S2][S4][S3]
En cas de suspension du contrat de travail, elle peut réintégrer son poste à l'expiration de la période de suspension [S4][S3][S2][S1]
Le congé de maternité peut être prolongé jusqu'à quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective ou le règlement intérieur [S3][S4][S2][S1]
Le repos d'allaitement est garanti pendant les douze mois suivant la reprise du travail [S1][S2][S4][S3]
Le refus de ce repos spécial est puni d'une amende de 2.000 à 5.000 dirhams [S2][S1][S4][S3]
QUOTES:
U9 [S3]
U1 [S1]
U7 [S2]
U10 [S4]
```

## DEV-053-fr with 6 chunks

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Required articles [152, 161]. Retrieved articles [161, 165, 152, 156, 154, 269].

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

**S5**
La salariée a le droit de suspendre le contrat de travail pendant une période qui commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après la date de celui-ci. Si un état pathologique, attesté par certificat médical comme résultant de la grossesse ou des couches, rend nécessaire le prolongement de la période de suspension du contrat, le congé de maternité est augmenté de la durée de cet état pathologique, sans pouvoir excéder huit semaines avant la date présumée de l'accouchement et quatorze semaines après la date de celui-ci. Quand l'accouchement a lieu avant la date présumée, la période de suspension du contrat de travail pourra être prolongée jusqu'à ce que la salariée épuise les quatorze semaines de suspension du contrat auxquelles elle a droit.

**S6**
Tout salarié a droit, à l'occasion de chaque naissance, à un congé de trois jours. Cette disposition s'applique en cas de reconnaissance par le salarié de la paternité d'un enfant. Ces trois jours peuvent être continus ou discontinus, après entente entre l'employeur et le salarié, mais doivent être inclus dans la période d'un mois à compter de la date de la naissance. Dans le cas où la naissance aurait lieu au cours d'une période de repos du salarié, par suite du congé annuel payé, de maladie ou d'accident de quelque nature qu'il soit, cette période est prolongée de la durée de trois jours susmentionnée.


### Reasoning cap 256

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
Le congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S3][S5][S4][S6]
Après le retour au travail, la mère salariée a droit quotidiennement, pendant les heures de travail, à un repos spécial pour allaitement, d'une demi-heure le matin et d'une demi-heure l'après-midi, rémunéré comme temps de travail [S1]
Le repos d'allaitement est accordé pendant la période de douze mois courante à compter de la date de la reprise du travail après l'accouchement [S1]
La suspension du contrat de travail pour l'élevage d'un enfant peut durer jusqu'à quatorze semaines [S4]
Le congé de maternité commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après [S5]
Le congé de maternité peut être prolongé si un état pathologique nécessite une période supplémentaire [S5][S4][S6][S1]
Le repos d'allaitement est indépendant des périodes de repos appliquées à l'entreprise [S1][S2][S3][S4]
Le congé de maternité de quatorze semaines est le droit standard pour les femmes enceintes attestées par certificat médical [S3][S4][S5][S6]
QUOTES:
U9 [S3]
U1 [S1]
U12 [S6]
U11 [S5]
```

### Reasoning cap 512

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
Le congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S3][S5][S4][S6]
Le repos d'allaitement après le retour au travail est de douze mois, avec un repos spécial rémunéré comme temps de travail d'une demi-heure le matin et d'une demi-heure l'après-midi chaque jour [S1]
La période de congé de maternité commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après [S5]
La mère peut également suspendre son contrat de travail jusqu'à quatorze semaines après l'accouchement, ou jusqu'à sept semaines si elle choisit de reprendre son emploi plus tôt [S4]
Le repos d'allaitement est accordé quotidiennement pendant les heures de travail, indépendant des autres périodes de repos de l'entreprise [S1][S2][S3][S4]
Le congé de maternité peut être prolongé de la durée de l'état pathologique si nécessaire, sans dépasser huit semaines avant l'accouchement et quatorze semaines après [S5]
Le repos d'allaitement est un droit quotidien pendant la période de douze mois suivant la reprise du travail [S1][S2][S3][S4]
Le congé de maternité de quatorze semaines est le droit standard pour la période de grossesse attestée par certificat médical [S3][S5][S4][S6]
QUOTES:
U9 [S3]
U1 [S1]
U10 [S4]
U11 [S5]
```

### Reasoning cap 1024

QUOTES_ONLY / missing_supporting_quote

```text
ANSWER:
Le congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S3][S5][S4][S6]
Le repos d'allaitement après le retour au travail est de douze mois, avec un repos spécial rémunéré comme temps de travail d'une demi-heure le matin et d'une demi-heure l'après-midi chaque jour [S1]
La période de congé de maternité commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après [S5]
La mère peut également suspendre son contrat de travail jusqu'à quatorze semaines après l'accouchement, ou jusqu'à sept semaines si elle choisit de reprendre son emploi plus tôt [S4]
Le repos d'allaitement est accordé quotidiennement pendant les heures de travail, indépendant des autres périodes de repos de l'entreprise [S1][S2][S3][S4]
Le congé de maternité peut être prolongé de la durée de l'état pathologique si nécessaire, sans dépasser huit semaines avant l'accouchement et quatorze semaines après [S5]
Le repos d'allaitement est un droit quotidien pendant la période de douze mois suivant la reprise du travail [S1][S2][S3][S4]
Le congé de maternité de quatorze semaines est le droit standard pour la période de grossesse attestée par certificat médical [S3][S5][S4][S6]
QUOTES:
U9 [S3]
U1 [S1]
U10 [S4]
U11 [S5]
```

## Manual source review

The first harness stopped when the shipped grammar refused six sources. This run reused its three top-four dismissal records and extended the source limit in the harness only. The limit of four citations per claim and four quote references per answer stayed in force. There were twelve completed calls across the two runs.

- Dismissal with four chunks. The 256-cap abstention avoided guessing the missing eligibility rule. Both higher-cap drafts gave the payment bands but misstated eligibility. The validator accepted both.
- Dismissal with six chunks. Article 52 reached the model. At 256 the draft gave the six-month condition and all four rates, but omitted the supporting quote for Article 52 and added adjacent topics. At 512 the draft gave the correct condition later, after conflating eligibility and calculation, and included formatting chatter. At 1,024 the draft gave the correct condition and rates and supplied the eligibility quote, but retained the misleading opening and included a formatting instruction in the answer. The automatic acceptance at that tier failed manual review.
- Maternity with four chunks. The 256 cap produced an unnecessary abstention. The two larger caps produced the same draft. It recovered the main durations but confused the more favourable terms exception and added irrelevant material. The validator returned quotes.
- Maternity with six chunks. All caps produced the core durations. All fell back to quotes and included extra provisions with loose or unsupported wording. The higher caps produced the same draft and blurred the conditions for a separate suspension of the contract.

None produced a clean, complete, accepted answer on manual review. The experiment measures two seen cases and cannot establish a production budget. A provisional host candidate is to preserve 1,536 generated tokens, try 512 reasoning tokens on compound questions and spend input budget on evidence for missing parts. A blanket six-chunk allocation and a universal 1,024 reasoning cap are unsupported by these results.
