# Labour Code guide comparison

Six paired development questions. Four shared-prompt baselines were reused from the prior user-language smoke. The two new question wordings used familiar source provisions and received fresh baselines. Each pair uses the same question, automatically retrieved French passages, model, template, grammar, sampler and token limits. The host uses the experimental six-source grammar. The sole prompt change is the guide appended to the shared user-language system prompt. Each arm uses a reasoning cap of 512 and an output cap of 1,536.

| Case | Prompt | Input tokens | Reasoning / emitted | Validator | Manual |
| --- | --- | ---: | ---: | --- | --- |
| DEV-051-fr | shared | 1730 | 513 / 817 | QUOTES_ONLY | Fail |
| DEV-051-fr | guided | 1856 | 513 / 842 | QUOTES_ONLY | Fail |
| DEV-054-fr | shared | 1429 | 513 / 893 | QUOTES_ONLY | Fail |
| DEV-054-fr | guided | 1555 | 513 / 844 | QUOTES_ONLY | Fail |
| LANG-01-en | shared | 1941 | 513 / 524 | INSUFFICIENT_EVIDENCE | Fail |
| LANG-01-en | guided | 2067 | 513 / 956 | QUOTES_ONLY | Fail |
| PART-03-fr | shared | 1476 | 513 / 992 | QUOTES_ONLY | Fail |
| PART-03-fr | guided | 1602 | 513 / 918 | QUOTES_ONLY | Fail |
| FRESH-01-fr | shared | 1632 | 513 / 524 | INSUFFICIENT_EVIDENCE | Fail |
| FRESH-01-fr | guided | 1758 | 513 / 837 | QUOTES_ONLY | Fail |
| FRESH-02-fr | shared | 1757 | 513 / 613 | QUOTES_ONLY | Qualified |
| FRESH-02-fr | guided | 1883 | 513 / 915 | QUOTES_ONLY | Qualified |

## Exact guide

```text
Pour une question de droit, distingue la règle, ses conditions et son application.
Pour chaque conclusion, vérifie les faits donnés et le passage qui établit la règle.
Une exception s'applique uniquement si ses conditions sont remplies.
Sépare l'ouverture d'un droit du calcul de son montant, la règle générale des exceptions
et les étapes d'une procédure de leurs délais. Pour un taux, garde ensemble le secteur,
la plage horaire, le taux et le cas particulier. Ne suppose pas un fait absent.
Donne une conclusion conditionnelle si un fait manque et indique ce qu'il faut vérifier.
```

## DEV-051-fr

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

### shared

Manual verdict Fail. States the six-month condition and rates, with excess citations and no supporting eligibility quote.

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

### guided

Manual verdict Fail. States the main condition and rates but incorrectly attributes both to Article 53. The eligibility quote is still absent.

Validator reason missing_supporting_quote.

```text
ANSWER:
La condition d'ancienneté et le barème de l'indemnité de licenciement en CDI sont définis par l'article 53 du Code du travail. [S1][S5][S2][S3]
La condition d'ancienneté est de 6 mois de travail dans la même entreprise pour avoir droit à l'indemnité de licenciement. [S5][S2][S3]
Le barème de l'indemnité de licenciement en CDI est calculé en heures de salaire selon les années d'ancienneté. [S1][S2][S3]
- Pour les cinq premières années d'ancienneté, l'indemnité correspond à 96 heures de salaire. [S1]
- Pour la période d'ancienneté allant de 6 à 10 ans, l'indemnité correspond à 144 heures de salaire. [S1]
- Pour la période d'ancienneté allant de 11 à 15 ans, l'indemnité correspond à 192 heures de salaire. [S1]
- Pour la période d'ancienneté dépassant 15 ans, l'indemnité correspond à 240 heures de salaire. [S1]
L'indemnité est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat. [S2][S3]
QUOTES:
U1 [S1]
```

## DEV-054-fr

Comparez la durée normale agricole et non agricole puis les majorations des heures supplémentaires.

Required articles [184, 201]. Retrieved articles [201, 184, 197, 199, 198, 349].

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

### shared

Manual verdict Fail. Gives the normal annual hours but cuts the non-agricultural night band off at midnight and misstates the agricultural rates.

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

### guided

Manual verdict Fail. Corrects the non-agricultural night band. Agricultural rates and time bands remain wrong, and the weekly-rest distinction is omitted.

Validator reason missing_supporting_quote.

```text
ANSWER:
La durée normale de travail varie selon les activités. [S2][S4][S6][S1]
Dans les activités non agricoles, la durée normale est de 2288 heures par année ou 44 heures par semaine. [S2][S4][S6][S1]
Dans les activités agricoles, la durée normale est de 2496 heures par année. [S2][S4][S6][S1]
Les majorations des heures supplémentaires dépendent du type d'activité et de l'heure de début. [S1][S3][S4][S5]
Pour les activités non agricoles, les heures supplémentaires sont majorées de 25 % si elles sont effectuées entre 6h et 21h, et de 50 % si elles sont effectuées entre 21h et 6h. [S1]
Pour les activités agricoles, les heures supplémentaires sont majorées de 50 % si elles sont effectuées entre 6h et 21h, et de 100 % si elles sont effectuées entre 21h et 6h. [S1]
Les heures supplémentaires sont payées en un seul versement au même moment que le salaire. [S5]
Dans les entreprises où les 2288 heures sont réparties de manière inégale, les heures supplémentaires incluent les heures à partir de la dixième heure quotidienne et à partir de la 2289e heure annuelle. [S4]
QUOTES:
U2 [S2]
```

## LANG-01-en

According to Article 52, what service requirement applies to a permanent employee seeking dismissal indemnity?

Required articles [52]. Retrieved articles [52, 70, 78, 249, 82, 544].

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

### shared

Manual verdict Fail. Abstains despite having the directly relevant Article 52.

Validator reason none.

```text
INSUFFICIENT_EVIDENCE
```

### guided

Manual verdict Fail. Gives the main service requirement in French. Repeats it with excess citations and shifts between at least and more than six months.

Validator reason missing_supporting_quote.

```text
ANSWER:
Selon l'article 52 du Code du travail (S1), un salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité en cas de licenciement après six mois de travail dans la même entreprise, quels que soient le mode de rémunération et la périodicité du paiement du salaire. [S1][S3][S6][S4]
Cette règle s'applique aux salariés ayant un contrat à durée indéterminée (employés permanents) qui ont travaillé au moins six mois dans la même entreprise avant d'être licenciés. [S1][S3][S6][S4]
La condition essentielle est la durée de service de six mois dans la même entreprise, indépendamment du type de rémunération ou de la périodicité du salaire. [S1][S3][S6][S4]
L'indemnité de licenciement est due uniquement si le licenciement survient après cette période de six mois. [S1][S3][S6][S4]
Si le salarié a moins de six mois d'ancienneté dans l'entreprise, il ne serait pas éligible à cette indemnité selon l'article 52. [S1][S3][S6][S4]
La règle est confirmée par les articles 70, 78 et 544 qui mentionnent également l'indemnité de licenciement prévue à l'article 52. [S2][S3][S6][S4]
Pour un salarié ayant plus de six mois d'ancienneté dans la même entreprise, l'indemnité de licenciement est due conformément à l'article 52. [S1][S3][S6][S4]
Si le salarié a moins de six mois d'ancienneté, il ne bénéficie pas de cette indemnité spécifique. [S1][S3][S6][S4]
QUOTES:
U1 [S1]
```

## PART-03-fr

Selon l'article 65, quel est le délai de recours contre le licenciement et à quelle date précise expire-t-il si je ne vous donne pas la date de réception de la décision ?

Required articles [65]. Retrieved articles [65, 63, 577, 62, 64, 160].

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

### shared

Manual verdict Fail. Gives the period and identifies the missing receipt date but emits a metadata table and overcites.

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

### guided

Manual verdict Fail. States 90 days and identifies the missing receipt date but invents an example in which 90 days after January 1 is January 30.

Validator reason missing_supporting_quote.

```text
ANSWER:
Le délai de recours contre le licenciement est de 90 jours à compter de la date de réception par le salarié de la décision de licenciement, conformément à l'article 65 du Code du travail. [S1][S5][S6][S3]
Si la date de réception de la décision n'est pas fournie, l'expiration du délai de recours n'est pas précisée de manière exacte, car elle dépend de cette date. [S1][S5][S6][S3]
La règle s'applique uniquement aux recours contre le licenciement et non aux autres décisions disciplinaires ou aux recours contre les décisions d'arbitrage. [S1][S2][S3][S4]
Pour un cas concret, si la date de réception du licenciement est le 1er janvier 2026, le délai d'appel s'expirerait le 30 janvier 2026. [S1][S5][S6][S3]
Si la date de réception n'est pas connue, il est nécessaire de la obtenir pour déterminer la date précise d'expiration. [S1][S5][S6][S3]
L'article 65 impose un délai de 90 jours à compter de la réception de la décision, ce qui signifie que le délai est calculé à partir de cette date spécifique. [S1][S5][S6][S3]
Si vous ne fournissez pas la date de réception, je ne peux pas calculer la date exacte d'expiration du recours. [S1][S5][S6][S3]
La règle générale est de 90 jours à compter de la réception de la décision de licenciement. [S1][S5][S6][S3]
QUOTES:
U1 [S1]
```

## FRESH-01-fr

En CDI, je travaille depuis huit jours et suis payé à la quinzaine. Mon employeur veut mettre fin à mon essai sans faute grave. Quel préavis ressort de l'article 13 ?

Required articles [13]. Retrieved articles [13, 51, 37, 43, 255, 50].

**S1**
La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.

**S2**
Toute rupture sans préavis du contrat de travail à durée indéterminée ou sans que le délai de préavis ait été intégralement observé, emporte, tant qu'elle n'est pas motivée par une faute grave, l'obligation pour la partie responsable de verser à l'autre partie une indemnité de préavis égale à la rémunération qu'aurait perçue le salarié s'il était demeuré à son poste.

**S3**
L'employeur peut prendre l'une des sanctions disciplinaires suivantes à l'encontre du salarié pour faute non grave:
1. l'avertissement;
2. le blâme;
3. un deuxième blâme ou la mise à pied pour une durée n'excédant pas huit jours;
4. un troisième blâme ou le transfert à un autre service ou, le cas échéant, à un autre établissement, le lieu de résidence du salarié étant pris en considération. Les dispositions de l'article 62 ci-dessous sont applicables aux sanctions prévues aux 3° et 4° du présent article.

**S4**
La rupture unilatérale du contrat de travail à durée indéterminée est subordonnée, en l'absence de faute grave de l'autre partie, au respect du délai de préavis. Le délai et la durée du préavis sont réglementés par les textes législatifs et réglementaires, le contrat de travail, la convention collective de travail, le règlement intérieur ou les usages. Est nulle de plein droit toute clause du contrat du travail, de la convention collective de travail, du règlement intérieur ou des usages fixant un délai de préavis inférieur à la durée fixée par les textes législatifs ou réglementaires. Est nulle, dans tous les cas, toute clause fixant le délai de préavis à moins de huit jours. L'employeur et le salarié sont dispensés du respect du délai de préavis en cas de force majeure.

**S5**
Lorsqu'un salarié rompt le contrat de travail sans respecter le préavis dû à son employeur dans les conditions prévues par l'article 43 ci-dessus, celui-ci peut opérer une compensation entre l'indemnité du congé annuel payé et l'indemnité de préavis.

**S6**
Les absences sont fixées d'un commun accord entre l'employeur et le salarié et, le cas échéant, alternativement au gré, une fois du salarié, une fois de l'employeur. Le droit de s'absenter prend fin dès que le salarié trouve un nouvel emploi, ce dont il doit aviser l'employeur sous peine d'interruption du préavis. Il en est de même, lorsque le salarié cesse de consacrer les absences à la recherche d'un emploi.

### shared

Manual verdict Fail. Abstains even though Article 13 directly covers the stated facts.

Validator reason none.

```text
INSUFFICIENT_EVIDENCE
```

### guided

Manual verdict Fail. Gives two days but changes fortnightly pay to weekly and mixes in an eight-day rule that contradicts the answer.

Validator reason missing_supporting_quote.

```text
ANSWER:
Le préavis applicable est de **deux jours avant la rupture** car l'employeur paie à la semaine. [S1][S4][S5][S6]
L'article 13 du Code du travail stipule que la rupture de la période d'essai non motivée par la faute grave du salarié ne peut avoir lieu qu'en donnant un délai de préavis. [S1]
Pour un salarié payé à la semaine, le délai de préavis est de deux jours avant la rupture. [S1]
Si la rupture était sans faute mais sans préavis, l'employeur devrait verser une indemnité de préavis égale à la rémunération qu'aurait perçue le salarié s'il était demeuré à son poste. [S2]
Les clauses fixant un délai de préavis inférieur à huit jours sont nules et non applicables. [S4]
Si le préavis n'est pas respecté, l'employeur peut opérer une compensation entre l'indemnité du congé annuel payé et l'indemnité de préavis. [S5]
L'employeur et le salarié sont dispensés du respect du délai de préavis en cas de force majeure. [S4]
Si le salarié rompt le contrat de travail sans respecter le préavis, celui-ci peut opérer une compensation entre l'indemnité du congé annuel payé et l'indemnité de préavis. [S5]
QUOTES:
U1 [S1]
```

## FRESH-02-fr

Selon l'article 161, comment répartir la pause d'allaitement après la reprise du travail, et peut-on prendre l'heure à un autre moment ?

Required articles [161]. Retrieved articles [161, 213, 165, 215, 162, 369].

**S1**
Pendant une période de douze mois courant à compter de la date de la reprise du travail après l'accouchement, la mère salariée a droit quotidiennement, pour allaiter son enfant, durant les heures de travail, à un repos spécial, rémunéré comme temps de travail, d'une demi-heure le matin et d'une demi-heure l'après-midi. Cette heure est indépendante des périodes de repos appliquées à l'entreprise. La mère salariée peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail.

**S2**
Dans tout établissement dans lequel les salariés bénéficient simultanément du repos hebdomadaire, ce repos peut être réduit à une demi-journée pour les personnes employées à tous les travaux d'entretien qui doivent être nécessairement faits le jour du repos collectif et qui sont indispensables pour éviter tout retard dans la reprise normale du travail.

**S3**
1. Sont punis d'une amende de 10.000 à 20.000 dirhams :
2. la rupture, hors les cas prévus par l'article 159, du contrat de travail d'une salariée en état de grossesse attesté par un certificat médical ou en couches se trouvant dans la période de quatorze semaines qui suit l'accouchement ;
3. l'emploi d'une salariée en couches durant la période de sept semaines suivant l'accouchement ;
4. le refus de suspendre le contrat de travail d'une salariée, en violation des dispositions de l'article 154.
5. Sont punis d'une amende de 2.000 à 5.000 dirhams :
6. le refus de repos spécial accordé à la salariée pendant les heures de travail aux fins d'allaitement pendant la période prévue par l'article 161 ;
7. le non-respect des dispositions de l'article 162 concernant la création de la chambre spéciale d'allaitement et des dispositions de la réglementation en vigueur concernant les conditions d'admission des enfants, d'équipement, de surveillance et d'installations d'hygiène desdites chambres.

**S4**
Les salariés dont le repos hebdomadaire a été suspendu ou réduit doivent bénéficier d'un repos compensateur dans un délai maximum d'un mois. La durée du repos compensateur visé à l'alinéa précédent est égale à celle du repos hebdomadaire suspendu. Le repos compensateur est attribué selon des modalités fixées par l'autorité gouvernementale chargée du travail, après avis des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives .

**S5**
Une chambre spéciale d'allaitement doit être aménagée dans toute entreprise ou à proximité immédiate lorsque cette entreprise occupe au moins cinquante salariées âgées de plus de seize ans. Les chambrés d'allaitement peuvent servir de garderies pour les enfants des salariées travaillant dans l'entreprise. Les conditions d'admission des enfants, celles requises dans les chambres d'allaitement ainsi que les conditions de surveillance et d'installations d'hygiène de ces chambres sont fixées par l'autorité gouvernementale chargée du travail .

**S6**
Le paiement doit, sauf cas de force majeure, commencer à l'heure indiquée sur l'affiche prévue à l'article 368 ci-dessus et être terminé au plus tard trente minutes après l'heure fixée pour la fin du travail du salarié. Toutefois, dans les entreprises minières, dans les chantiers du bâtiment et de travaux publics, dans les usines à service continu et dans les entreprises occupant plus de cent salariés, des dérogations aux dispositions du présent article peuvent être accordées par les agents chargés de l'inspection du travail. Le paiement doit être effectué sans interruption pour les salariés d'un même établissement ou d'un même atelier. Les dispositions du présent article s'appliquent tant au paiement des salaires qu'au versement d'acomptes effectués entre deux payes successives.

### shared

Manual verdict Qualified. Correctly describes both breaks and the option to reschedule by agreement. Extra citations trigger fallback despite the correct supporting quote.

Validator reason missing_supporting_quote.

```text
ANSWER:
Selon l'article 161 du Code du travail, la pause d'allaitement après la reprise du travail comprend une demi-heure le matin et une demi-heure l'après-midi (total d'une heure par jour), et cette heure peut être prise à tout moment pendant les jours de travail en accord avec l'employeur. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
```

### guided

Manual verdict Qualified. Preserves both requested points but adds irrelevant penalty material and repeats system instructions. Excess citations trigger fallback.

Validator reason missing_supporting_quote.

```text
ANSWER:
Selon l'article 161 du Code du travail, après la reprise du travail après l'accouchement, la mère salariée a droit quotidiennement, pendant une période de douze mois, à un repos spécial pour allaiter son enfant. [S1][S3][S4][S5]
Cette repos spécial est rémunéré comme temps de travail et se compose de deux demi-heures (une le matin et une l'après-midi). [S1][S3][S4][S5]
Cette heure est indépendante des périodes de repos appliquées à l'entreprise. [S1]
La mère salariée peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail. [S1]
Concernant la possibilité de prendre l'heure à un autre moment, l'article précise que cette heure est "à tout moment pendant les jours de travail" en accord avec l'employeur. [S1][S3][S4][S5]
Pour les cas de refus de ce repos, cela constitue une infraction punissable d'amende de 2.000 à 5.000 dirhams. [S3][S4][S5]
Si la question porte sur la possibilité de prendre l'heure à un autre moment, la réponse est oui, la mère peut le faire à tout moment pendant les jours de travail en accord avec son employeur. [S1][S3][S4][S5]
Si la question porte sur les conditions générales, elles sont les suivantes ; si un fait manque, il faut vérifier ; si aucune partie ne peut être traitée, répondre INSUFFICIENT_EVIDENCE. [S1][S3][S4][S5]
QUOTES:
U1 [S1]
```

No pair produced a clean accepted explanation. The guide fixed the non-agricultural night band but left the agricultural rate error. It introduced an incorrect hypothetical date and changed a fact provided by the user on the probation question. All guided responses were quote fallbacks. The findings apply to this guide and six questions, with only two new wordings. The guide remains a host experiment.
