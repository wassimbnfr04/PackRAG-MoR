# Host coverage comparison

58 supported French probes from the frozen development set. Article-level Recall@4 is averaged per question using the first four physical retrieval hits. Prompt coverage counts the required article IDs in the selected chunks, so a hit on a split article alone does not prove full-span coverage. Cases without native generation used a stub to inspect the actual prepared prompt. Their synthetic output states are excluded from the answer review.

V3 adds an opt-in split for coordinated French topic requests. Two focus embeddings rank the existing candidate pool with the whole question contributing 25% of the score. Existing companion closure and the four-chunk and token budgets apply. Real runs use the same pinned LFM2.5 and grounded profile with the 256-token reasoning cap.

| Selector | Retrieval Recall@4 | Complete in prompt | Complete on multi-article probes |
| --- | ---: | ---: | ---: |
| v2 | 88.79% | 33/58 | 0/8 |
| v3 | 88.79% | 33/58 | 0/8 |

## DEV-049-fr / OUTPUT_REJECTED

Donnez les durées d'essai en CDI et la règle de préavis si l'essai cesse après une semaine.

Expected evidence articles for review [13, 14]. Retrieved in order ['13', '14', '502', '49', '80', '50', '327', '500', '82', '48', '540', '448', '47', '42', '45', '501'].
Validator reason invalid_quote_reference.

**S1 / Article 13**

La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.

```text
ANSWER:
La période d'essai en CDI est définie par le Code du travail (Article 13) [S1]
Si l'essai cesse après une semaine de travail, la rupture ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants [S1]
- Deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine [S1]
- Huit jours avant la rupture s'il est payé au mois [S1]
Si le licenciement a lieu après l'expiration de la période d'essai sans faute grave, le délai de préavis ne peut être inférieur à huit jours [S1]
QUOTES:
U1 [S1]
U1 [S1]
```

Article 13 supports the two- and eight-day notice periods. The answer omitted the serious-misconduct exception for ending the trial and could not supply the trial durations from Article 14. Duplicate U1 caused rejection.

## DEV-051-fr / ANSWER_ACCEPTED

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Expected evidence articles for review [52, 53]. Retrieved in order ['53', '55', '59', '351', '52', '78', '56', '58', '234', '57', '350', '71', '151', '12', '409', '293'].
Validator reason none.

**S1 / Article 53**

Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**S2 / Article 350**

A moins que le salaire ne soit basé sur l'ancienneté, en vertu d'une clause du contrat de travail, du règlement intérieur ou d'une convention collective de travail, tout salarié doit bénéficier d'une prime d'ancienneté dont le montant est fixé à : - 5% du salaire versé, après deux ans de service ; - 10 % du salaire versé, après cinq ans de service ; - 15 % du salaire versé, après douze ans de service ; - 20% du salaire versé, après vingt ans de service ; - 25% du salaire versé, après vingt-cinq ans de service.

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est définie par le Code du travail selon le nombre d'années de travail effectif. [S1][S2]
Les tranches du barème sont les suivantes - 96 heures de salaire pour les cinq premières années d'ancienneté ; 144 heures de salaire pour la période allant de 6 à 10 ans ; 192 heures de salaire pour la période allant de 11 à 15 ans ; 240 heures de salaire pour la période dépassant 15 ans. [S1]
Le Code du travail précise également que des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. [S1][S2]
La prime d'ancienneté (distincte de l'indemnité de licenciement) est fixée à - 5% du salaire après deux ans de service ; 10% après cinq ans ; 15% après douze ans ; 20% après vingt ans ; 25% après vingt-cinq ans. [S2][S1]
Note - L'indemnité de licenciement est calculée en heures de salaire, pas en pourcentage de salaire. [S1][S2]
La question porte spécifiquement sur l'indemnité de licenciement, qui est calculée selon les tranches décrites ci-dessus. [S1][S2]
Les tranches sont cumulatives selon l'ancienneté - les montants s'appliquent progressivement à partir de la première année. [S1][S2]
Pour les CDI, l'indemnité est calculée en heures de salaire correspondant aux années d'ancienneté. [S1][S2]
QUOTES:
U1 [S1]
U2 [S2]
```

The rates agree with Article 53, but Article 350 covers a separate seniority bonus and cannot establish dismissal eligibility. Article 52 never reached the model. The answer confused amount with eligibility, omitted six months in the same enterprise, and was automatically accepted.

## DEV-053-fr / OUTPUT_REJECTED

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Expected evidence articles for review [152, 161]. Retrieved in order ['161', '165', '152', '156', '154', '269', '162', '241', '215', '224', '236', '153', '254', '240', '52', '274'].
Validator reason invalid_quote_reference.

**S1 / Article 161**

Pendant une période de douze mois courant à compter de la date de la reprise du travail après l'accouchement, la mère salariée a droit quotidiennement, pour allaiter son enfant, durant les heures de travail, à un repos spécial, rémunéré comme temps de travail, d'une demi-heure le matin et d'une demi-heure l'après-midi. Cette heure est indépendante des périodes de repos appliquées à l'entreprise. La mère salariée peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail.

```text
ANSWER:
Le congé de maternité dure douze mois à compter de la date de reprise du travail après l'accouchement [S1]
La mère salariée a droit quotidiennement, pendant les heures de travail, à un repos spécial pour allaiter son enfant [S1]
Ce repos est rémunéré comme temps de travail, d'une demi-heure le matin et d'une demi-heure l'après-midi [S1]
Cette heure est indépendante des périodes de repos appliquées à l'entreprise [S1]
La mère peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail [S1]
QUOTES:
U1 [S1]
U1 [S1]
```

Article 161 supports twelve months of access to nursing breaks following return to work. The answer falsely described this as twelve months of maternity leave. Article 152 was absent. The duplicate quotation reference triggered rejection.

## DEV-055-fr / INSUFFICIENT_EVIDENCE

Comment calculer le congé annuel de base puis sa majoration d'ancienneté ?

Expected evidence articles for review [231, 232]. Retrieved in order ['234', '354', '245', '350', '351', '240', '235', '264', '239', '241', '258', '355', '353', '265', '53', '352'].
Validator reason none.

**S1 / Article 234**

La durée des services ouvrant droit au congé supplémentaire d'ancienneté défini à l'article 232 ci-dessus est appréciée soit à la date de départ en congé annuel payé, soit à la date d'expiration du contrat lorsque celui-ci ouvre droit à l'attribution d'une indemnité compensatrice du congé annuel payé.

```text
INSUFFICIENT_EVIDENCE
```

The model correctly abstained on Article 234 alone. That provision addresses the date used to assess service for the supplement, while the requested calculation requires Articles 231 and 232.
