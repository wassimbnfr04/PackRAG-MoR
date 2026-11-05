# Reasoning headroom and manual source review

Four frozen prompts using the same model, question, retrieved passages, grammar and greedy sampler. The 512 baseline is reused. The 1,024 replay keeps the 1,536 total output ceiling. For failed cases the natural arm removes the separate reasoning cap and allows up to 12,288 emitted tokens in a 16,384-token host context. The two new runs verified identical prompt token hashes within each case. Timings describe host inference.

The reasoning count includes the closing token. The final partition includes the terminal token when returned. When the model does not close reasoning, the result has no final partition. The report records counts and final text only.

| Case | Reasoning cap | Reasoning partition | Final partition | Total emitted | End | Validator | Model seconds |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| DEV-051-fr | 512 | 513 | 304 | 817 | eos | QUOTES_ONLY | 70.8 |
| DEV-054-fr | 512 | 513 | 380 | 893 | eos | QUOTES_ONLY | 63.8 |
| LANG-01-en | 512 | 513 | 11 | 524 | eos | INSUFFICIENT_EVIDENCE | 41.0 |
| PART-03-fr | 512 | 513 | 479 | 992 | eos | QUOTES_ONLY | 67.9 |
| DEV-051-fr | 1024 | 1025 | 11 | 1036 | eos | INSUFFICIENT_EVIDENCE | 68.7 |
| DEV-054-fr | 1024 | 1025 | 290 | 1315 | eos | QUOTES_ONLY | 71.2 |
| LANG-01-en | 1024 | 1025 | 405 | 1430 | eos | QUOTES_ONLY | 79.4 |
| PART-03-fr | 1024 | 1025 | 450 | 1475 | eos | QUOTES_ONLY | 72.1 |
| DEV-051-fr | natural | 2046 | 197 | 2243 | eos | QUOTES_ONLY | 105.7 |
| DEV-054-fr | natural | 1597 | 396 | 1993 | eos | QUOTES_ONLY | 98.5 |
| LANG-01-en | natural | 2029 | 81 | 2110 | eos | QUOTES_ONLY | 108.1 |
| PART-03-fr | natural | 1056 | 411 | 1467 | eos | QUOTES_ONLY | 82.7 |

## DEV-051-fr

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Retrieved articles [53, 55, 59, 351, 52, 78]. Required articles [52, 53].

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

### 512

The draft gives the eligibility period and bands but omits the eligibility quote, repeats the rule and attaches unnecessary citations.

Validator reason missing_supporting_quote.

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est de 6 mois de travail dans la même entreprise. [S5][S1][S2][S3]
Les tranches du barème de l'indemnité de licenciement en CDI sont les suivantes, basées sur le nombre d'années d'ancienneté effectif (ou fraction d'année) de travail dans la même entreprise ou chez le même employeur. [S1]
- 5 premières années d'ancienneté (jusqu'à 5 ans) → 96 heures de salaire [S1]
- Période d'ancienneté de 6 à 10 ans → 144 heures de salaire [S1]
- Période d'ancienneté de 11 à 15 ans → 192 heures de salaire [S1]
- Ancienneté dépassant 15 ans → 240 heures de salaire [S1]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat. [S2]
Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité en cas de licenciement après six mois de travail dans la même entreprise. [S5]
QUOTES:
U1 [S1]
```

### 1024

The model abstains even though Articles 52 and 53 supply the requested condition and rates.

Validator reason none.

```text
INSUFFICIENT_EVIDENCE
```

### natural

The main condition and rates are present. The last line turns a condition for indemnity into a claim about when dismissal is possible. The eligibility quote is still absent.

Validator reason missing_supporting_quote.

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est d'avoir travaillé au moins six mois dans la même entreprise. [S5]
Le barème est structuré en tranches horaires selon le nombre d'années d'ancienneté. [S1]
Les tranches sont les suivantes ; 96 heures de salaire pour les cinq premières années d'ancienneté, 144 heures pour la période allant de 6 à 10 ans, 192 heures pour la période allant de 11 à 15 ans, et 240 heures pour la période dépassant 15 ans. [S1]
L'indemnité est calculée pour chaque année ou fraction d'année de travail effectif. [S1]
Sous CDI, le licenciement est possible après six mois de travail dans la même entreprise. [S5]
QUOTES:
U1 [S1]
```

## DEV-054-fr

Comparez la durée normale agricole et non agricole puis les majorations des heures supplémentaires.

Retrieved articles [201, 184, 197, 199, 198, 349]. Required articles [184, 201].

**S1**
Quel que soit le mode de rémunération du salarié, les heures supplémentaires donnent lieu à une majoration de salaire de 25 % si elles sont effectuées entre 6 heures et 21 heures pour les activités non agricoles et entre 5 heures et 20 heures pour les activités agricoles, et de 50 % si elles sont effectuées entre 21 heures et 6 heures pour les activités non agricoles et entre 20 heures et 5 heures pour les activités agricoles. La majoration est portée respectivement à 50 % et à 100 % si les heures supplémentaires sont effectuées le jour du repos hebdomadaire du salarié, même si un repos compensateur lui est accordé.

**S2**
Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.

**S3**
Les heures supplémentaires effectuées, en application de l'article 196 ci-dessus, au-delà de la durée normale hebdomadaire sont calculées en tenant compte des heures accomplies conformément aux articles 190 et 192 ci-dessus. Sont considérées comme heures supplémentaires les heures de travail accomplies au-delà de la durée normale de travail du salarié.

**S4**
Dans les entreprises où les 2288 heures de travail sont réparties d'une manière inégale sur l'année, sont considérées comme heures supplémentaires les heures de travail accomplies quotidiennement à partir de la dixième heure incluse. Sont également considérées comme heures supplémentaires de travail, les heures effectuées annuellement à partir de la 2289e heure incluse.

**S5**
Les heures supplémentaires sont payées en un seul versement en même temps que le salaire dû.

**S6**
Les dispositions de l'article précédent s'appliquent également dans les activités non agricoles pour les heures effectuées en sus des huit premières heures, lorsqu'en raison de la répartition des heures du travail dans la semaine, la durée quotidienne du travail excède huit heures.

### 512

The annual hours are correct. The draft cuts off the non-agricultural night band at midnight and misstates the agricultural bands and rates.

Validator reason missing_supporting_quote.

```text
ANSWER:
La durée normale de travail est de 2288 heures par année (44 heures par semaine) dans les activités non agricoles, et de 2496 heures par année dans les activités agricoles (S2). [S2][S4][S6][S1]
Les majorations des heures supplémentaires varient selon le type d'activité et l'heure de début. [S1][S3][S4][S5]
Dans les activités non agricoles, les heures supplémentaires sont majorées de 25 % si elles sont effectuées entre 6 et 21 heures, et de 50 % si elles sont effectuées entre 21 et 24 heures. [S1]
Dans les activités agricoles, les heures supplémentaires sont majorées de 50 % si elles sont effectuées entre 6 et 21 heures, et de 100 % si elles sont effectuées entre 21 et 24 heures. [S1]
De plus, une majoration de 50 % et 100 % s'applique si les heures supplémentaires sont effectuées le jour du repos hebdomadaire du salarié, même si un repos compensateur lui est accordé. [S1]
Les heures supplémentaires sont payées en un seul versement en même temps que le salaire dû. [S5]
Les dispositions de l'article 349 s'appliquent également aux activités non agricoles pour les heures effectuées en sus des huit premières heures lorsque la durée quotidienne du travail excède huit heures. [S6][S1][S2][S4]
Sous ANSWER, écrire une affirmation vérifiable par ligne. [S2][S1][S4][S5]
QUOTES:
U2 [S2]
```

### 1024

The annual hours are correct but the same overtime-band errors remain. The draft quotes only the annual-hours source.

Validator reason missing_supporting_quote.

```text
ANSWER:
La durée normale de travail dans les activités non agricoles est de 2288 heures par année (44 heures par semaine), tandis que dans les activités agricoles, elle est de 2496 heures par année. [S2]
La durée normale de travail dans les activités non agricoles est de 2288 heures par année ou 44 heures par semaine. [S2]
La durée normale de travail dans les activités agricoles est fixée à 2496 heures dans l'année. [S2]
Les majorations des heures supplémentaires pour les activités non agricoles sont de 25 % entre 6 et 21 heures, et de 50 % entre 21 et 24 heures. [S1]
Les majorations des heures supplémentaires pour les activités agricoles sont de 50 % entre 6 et 21 heures, et de 100 % entre 21 et 24 heures. [S1]
Une majoration de 50 % et 100 % s'applique si les heures supplémentaires sont effectuées le jour du repos hebdomadaire du salarié. [S1]
Les heures supplémentaires sont payées en un seul versement en même temps que le salaire dû. [S5]
Les dispositions de l'article précédent s'appliquent également dans les activités non agricoles pour les heures effectuées en sus des huit premières heures. [S6]
QUOTES:
U2 [S2]
```

### natural

The explanatory lines still misstate the overtime bands and rates. A stray copied source line preserves the correct rates, contradicting the draft. The quote section supplies only the normal-hours source.

Validator reason missing_supporting_quote.

```text
ANSWER:
La durée normale de travail dans les activités non agricoles est de 2288 heures par année (44 heures par semaine), tandis que dans les activités agricoles elle est de 2496 heures par année. [S2]
Dans les activités non agricoles, les heures supplémentaires sont majorées de 25 % entre 6 et 21 heures et de 50 % entre 21 et 24 heures. [S1]
Dans les activités agricoles, les heures supplémentaires sont majorées de 50 % entre 6 et 21 heures et de 100 % entre 21 et 24 heures. [S1]
Une majoration de 50 % et 100 % s'applique si les heures supplémentaires sont effectuées le jour du repos hebdomadaire du salarié. [S1]
Les heures supplémentaires sont payées en un seul versement en même temps que le salaire dû. [S5]
Dans les entreprises où les 2288 heures de travail sont réparties d'une manière inégale sur l'année, les heures de travail accomplies quotidiennement à partir de la dixième heure incluse sont considérées comme heures supplémentaires. [S4]
ANSWER_QUOTES_S2="Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. [S2]
ANSWER_QUOTES_S1_25="les heures supplémentaires donnent lieu à une majoration de salaire de 25 % si elles sont effectuées entre 6 heures et 21 heures pour les activités non agricoles et entre 5 heures et 20 heures pour les activités agricoles, et de 50 % si elles sont effectuées entre 21 heures et 6 heures pour les activités non agricoles et entre 20 heures et 5 heures pour les activités agricoles. [S1]
QUOTES:
U2 [S2]
```

## LANG-01-en

According to Article 52, what service requirement applies to a permanent employee seeking dismissal indemnity?

Retrieved articles [52, 70, 78, 249, 82, 544]. Required articles [52].

**S1**
Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité, en cas de licenciement après six mois de travail dans la même entreprise quels que soient le mode de rémunération et la périodicité du paiement du salaire.

**S2**
Les salariés bénéficient des indemnités de préavis et de licenciement prévues respectivement aux articles 51 et 52 ci-dessus, en cas de l'obtention ou non par l'employeur de l'autorisation de licenciement, conformément aux articles 66, 67 et 69 ci-dessus. Toutefois, en cas de licenciement conformément auxdits articles, sans l'autorisation précitée, les salariés licenciés ne bénéficient des dommages-intérêts prévus à l'article 41 ci-dessus que sur décision judiciaire s'ils ne sont pas réintégrés dans leurs postes tout en conservant leurs droits. L'employeur et les salariés peuvent recourir à la conciliation préliminaire conformément à l'article 41 ci-dessus ou au tribunal pour statuer sur le litige.

**S3**
Sont punis d'une amende de 300 à 500 dirhams :
1. le non-respect des dispositions relatives au préavis prévues aux articles 43 et 51 ci-dessus ;
2. le refus d'octroyer les permissions d'absence prévues à l'article 48 ci-dessus ou la durée des périodes d'absences inférieure à celles prescrites par ledit article ;
3. le défaut de paiement de l'indemnité de licenciement prévue à l'article 52 ci-dessus ;
4. la non application de l'article 53 ci-dessus pour le calcul de l'indemnité de licenciement ;
5. la non application de la majoration de l'indemnité de licenciement due aux délégués des salariés et représentants syndicaux dans l'entreprise prévue à l'article 58 ci-dessus ;
6. le défaut de mise à la disposition du salarié du certificat de travail prévu à l'article 72 ci-dessus ou le défaut de mention dans le certificat de l'une des indications prescrites par ledit article ou le défaut de délivrance dudit certificat dans le délai fixé audit article. L'amende est appliquée autant de fois qu'il y a de salariés à l'égard desquels les dispositions desdits articles n'ont pas été observées, sans toutefois que le total des amendes dépasse le montant de 20.000 dirhams. Est puni d'une amende de 2.000 à 5.000 dirhams le non-respect de la priorité de réembauchage prévue au dernier alinéa de l'article 71 ci- dessus ; Est punie d'une amende de 10.000 à 20.000 dirhams l'inobservation des dispositions des articles 66, 67 et 69 ci-dessus. d'industrie

**S4**
Le salarié a droit, pendant son congé annuel payé, à une indemnité équivalente à la rémunération qu'il aurait perçue s'il était en service.

**S5**
Les conséquences de la rupture du contrat de travail du voyageur, représentant ou placier par la volonté de l'une des parties, sont réglées comme suit :
1. quand la rupture intervient au cours de la période d'essai, il n'est dû aucune indemnité ;
2. quand la rupture intervient après l'expiration de la période d'essai et qu'elle est le fait de l'employeur, les dispositions suivantes doivent être observées : I. - S'il s'agit d'un contrat à durée indéterminée : a) - en cas d'inobservation du délai de préavis, il est dû au voyageur, représentant ou placier, à titre de salaire, le montant évalué en argent de tous les avantages directs et indirects qu'il aurait pu recueillir pendant le délai de préavis ; b) - en cas de rupture abusive, il lui est dû des dommages-intérêts et l'indemnité de licenciement prévus respectivement par les articles 41 et 52 ci-dessus. II. - S'il s'agit de la résiliation anticipée d'un contrat à durée déterminée, il est dû au représentant, voyageur ou placier : a) à titre de salaire, le montant des avantages directs ou indirects qu'il aurait recueillis jusqu'à expiration du contrat et, en outre, le montant des avantages que le salarié percevrait par suite de la rupture du contrat ; b) des dommages-intérêts dans les conditions prévues par l'article 33 ci-dessus.

**S6**
L'employeur est tenu de verser aux salariés qui ont cessé de travailler, en raison de la fermeture prévue au deuxième alinéa de l'article 543 ci-dessus, une rémunération pour la période de suspension du travail ou pour la période de fermeture de tout ou partie de l'établissement.

### 512

The model abstains despite having Article 52 first in the prompt.

Validator reason none.

```text
INSUFFICIENT_EVIDENCE
```

### 1024

The opening gives the service rule in French despite the English question. The draft adds unsupported generalizations and the validator falls back to quotes.

Validator reason numeric_not_in_cited_units.

```text
ANSWER:
Selon l'article 52 du Code du travail, les salariés liés par un contrat de travail à durée indéterminée ont droit à une indemnité en cas de licenciement après six mois de travail dans la même entreprise, indépendamment du mode de rémunération et de la périodicité du paiement du salaire. [S1]
Cette règle s'applique spécifiquement aux employés ayant un contrat à durée indéterminée et établit une exigence de service de six mois avant le droit à l'indemnité de licenciement. [S1]
L'indemnité de licenciement est prévue pour les salariés qui ont travaillé au moins six mois dans la même entreprise avant le licenciement. [S1]
Le texte de l'article 52 ne mentionne pas d'exceptions spécifiques pour les salariés ayant un contrat à durée indéterminée, ce qui confirme que cette exigence de six mois s'applique uniformément. [S1]
L'article 52 est distinct des autres articles sur les indemnités de préavis (article 51) et de licenciement (article 52 ci-dessus), mais il établit clairement le lien entre durée de service et droit à l'indemnité. [S1]
La règle est applicable à tous les salariés liés par un contrat à durée indéterminée, quel que soit leur secteur d'activité ou leur type de rémunération. [S1]
Il n'y a pas d'exceptions mentionnées dans l'article 52 concernant les salariés ayant un contrat à durée indéterminée, ce qui signifie que la règle s'applique de manière générale. [S1]
L'article 52 est le seul qui traite spécifiquement de l'exigence de service (six mois) pour le droit à l'indemnité de licenciement. [S1]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S3]
```

### natural

The core rule is supported by Article 52 and the correct unit is quoted. The answer is French despite the English question. The validator separately returns quotes only under its numeric citation check.

Validator reason numeric_not_in_cited_units.

```text
ANSWER:
Selon l'article 52 du Code du travail, les salariés liés par un contrat de travail à durée indéterminée ont droit à une indemnité en cas de licenciement après six mois de travail dans la même entreprise, indépendamment du mode de rémunération et de la périodicité du paiement du salaire. [S1]
QUOTES:
U1 [S1]
```

## PART-03-fr

Selon l'article 65, quel est le délai de recours contre le licenciement et à quelle date précise expire-t-il si je ne vous donne pas la date de réception de la décision ?

Retrieved articles [65, 63, 577, 62, 64, 160]. Required articles [65].

**S1**
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. Le délai précité doit être mentionné dans la décision de licenciement visée à l'article 63 ci-dessus.

**S2**
La décision des sanctions disciplinaires prévues à l'article 37 ci- dessus ou la décision de licenciement est remise au salarié intéressé en mains propres contre reçu ou par lettre recommandée avec accusé de réception, dans un délai de 48 heures suivant la date à laquelle la décision précitée a été prise. La justification du licenciement par un motif acceptable incombe à l'employeur. De même, il doit prouver, lorsqu'il le prétend, que le salarié a abandonné son poste.

**S3**
Les recours contre les décisions d'arbitrage doivent être formés dans un délai de quinze jours suivant la date de leur notification. Le recours est formé par lettre recommandée avec accusé de réception adressée au président de la chambre d'arbitrage. Sous peine d'irrecevabilité, la lettre doit indiquer les motifs du recours et être accompagnée d'une copie de la décision contre laquelle le recours a été formé.

**S4**
Avant le licenciement du salarié, il doit pouvoir se défendre et être entendu par l'employeur ou le représentant de celui-ci en présence du délégué des salariés ou le représentant syndical dans l'entreprise qu'il choisit lui-même dans un délai ne dépassant pas huit jours à compter de la date de constatation de l'acte qui lui est imputé. Il est dressé un procès-verbal à ce propos par l'administration de l'entreprise, signé par les deux parties, dont copie est délivrée au salarié. Si l'une des parties refuse d'entreprendre ou de poursuivre la procédure, il est fait recours à l'inspecteur de travail.

**S5**
Une copie de la décision de licenciement ou de la lettre de démission est adressée à l'agent chargé de l'inspection du travail. La décision de licenciement doit comporter les motifs justifiant le licenciement du salarié, la date à laquelle il a été entendu et être assortie du procès-verbal visé à l'article 62 ci-dessus. Le tribunal ne peut connaître que des motifs mentionnés dans la décision de licenciement et des circonstances dans lesquelles elle a été prise.

**S6**
Si un licenciement est notifié à la salariée avant qu'elle atteste de sa grossesse par certificat médical, elle peut, dans un délai de 15 jours à compter de la notification du licenciement, justifier de son état par l'envoi, à l'employeur, d'un certificat médical par lettre recommandée avec accusé de réception. Le licenciement se trouve de ce fait annulé, sous réserve des dispositions du 2e alinéa de l'article 159. Les dispositions des deux articles précédents ne font pas obstacle à l'échéance du contrat de travail à durée déterminée.

### 512

The draft gives the correct period and missing receipt date, but emits a stray metadata table and lacks matching quotes.

Validator reason missing_supporting_quote.

```text
ANSWER:
Le délai de recours contre le licenciement selon l'article 65 est de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. [S1][S2][S3][S4]
Si la date de réception de la décision n'est pas précisée, l'expiration du délai de recours est de 90 jours après cette date. [S1][S2][S3][S4]
La règle s'applique directement à l'article 65 du Code du travail, qui stipule explicitement ce délai. [S1][S2][S3][S4]
Le délai de 90 jours est calculé à partir de la date de réception de la décision par le salarié, et non à partir de la date de la décision elle-même. [S1][S2][S3][S4]
Si la date de réception n'est pas fournie, il est impossible de déterminer la date exacte d'expiration du délai. [S1][S2][S3][S4]
La source S1 est la référence principale pour cette information. [S1]
| Source | Title | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Article | Location | Coverage | Pack | Title | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Article | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Title | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Title | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Title | Locator | Unit | Reference | Description | Date | Status | Coverage | Pack | Title | Locator | Unit | Reference | D. [S1][S2][S3][S4]
| S1 | Code du travail — Article 65 | MA-65-99/fr/2011-10-26/art65 | U1 [S1][S2][S3][S4]
QUOTES:
U1 [S1]
```

### 1024

The draft gives the period and the missing receipt date, but adds unrelated deadlines and blanket citations. It fails the numeric citation check.

Validator reason numeric_not_in_cited_units.

```text
ANSWER:
Le délai de recours contre le licenciement selon l'article 65 est de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. [S1][S2][S3][S4]
Si la date de réception de la décision n'est pas précisée, l'expiration du délai de recours est donc de 90 jours après cette date. [S1][S2][S3][S4]
Cette règle s'applique directement à l'article 65 du Code du travail, qui établit ce délai spécifique pour les actions en justice concernant le licenciement. [S1][S2][S3][S4]
Le délai de 90 jours est mentionné explicitement dans l'article 65 et constitue la période maximale pour porter l'action devant le tribunal compétent. [S1][S2][S3][S4]
Lorsque la date de réception n'est pas fournie, il est impossible de calculer la date exacte d'expiration, mais le délai reste de 90 jours à partir de cette date. [S1][S2][S3][S4]
Les autres articles du Code du travail (articles 63, 577, 62, 64, 160) concernent des procédures différentes (délais de 48 heures, 15 jours, 8 jours, etc. [S2][S3][S4][S5]
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. [S1]
Si la date de réception n'est pas précisée, l'expiration du délai est donc de 90 jours après cette date. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

### natural

The draft answers the period and identifies the missing receipt date. It adds irrelevant deadlines and repeats the system formatting instructions as answer lines. The validator returns quotes only.

Validator reason numeric_not_in_cited_units.

```text
ANSWER:
Le délai de recours contre le licenciement selon l'article 65 est de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. [S1][S2][S3][S4]
Si la date de réception de la décision n'est pas précisée, l'expiration du délai de recours est donc de 90 jours après cette date. [S1][S2][S3][S4]
La règle s'applique directement à l'article 65 du Code du travail, qui stipule explicitement ce délai de 90 jours à compter de la réception de la décision par le salarié. [S1][S2][S3][S4]
Lorsque la date de réception n'est pas fournie, il est impossible de déterminer la date exacte d'expiration, mais le délai reste de 90 jours à partir de cette date. [S1][S2][S3][S4]
Les autres articles du Code du travail (articles 63, 577, 62, 64, 160) concernent des procédures distinctes (délais de 48 heures, 15 jours, 8 jours, etc. [S2][S3][S4][S5]
Sous ANSWER, écris une affirmation vérifiable par ligne. [S1][S2][S3][S4]
Sous QUOTES, ajoute les références exactes des unités qui soutiennent les affirmations. [S1][S2][S3][S4]
Chaque source citée doit avoir une unité correspondante. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

All four natural runs closed reasoning and stopped at EOS well below the 12,288 ceiling. None passed both source review and automatic validation. The result applies to the tested model, prompts, retrieved evidence and grammar. It does not establish a general inability to answer under other conditions.
