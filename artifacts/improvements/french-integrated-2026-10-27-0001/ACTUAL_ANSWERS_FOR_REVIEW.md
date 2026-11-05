# Actual integrated French questions, answers and selected evidence

All model calls entered PackRAG.answer. Expected article IDs and evaluator-selected passages were not passed to the runtime. The sources below are copied from each actual selected prompt after generation. Hidden initial reasoning is not stored.

Source-based assistant review is not independent legal approval. The first broad answer is materially wrong despite contract acceptance. FR12 is not fully adequate. FR14 has a layout-only original rejection; the replay did not regenerate its answer.

## smoke-0001

Pour une salariée dont la grossesse est attestée médicalement, les quatorze semaines de congé de maternité empêchent-elles une durée contractuelle plus favorable ?

### Actual completed answer

Non, les quatorze semaines de congé de maternité ne prévent pas une durée contractuelle plus favorable. [S1] L'article 152 du Code du travail stipule que la salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf dispositions plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur. [S1] En revanche, l'article 231 du Code du travail prévoit un congé annuel payé de 1,5 jour par mois de service (et 2 jours pour les moins de 18 ans), ce qui peut constituer une durée contractuelle plus favorable que le congé de maternité de 14 semaines. [S2] Ainsi, si le contrat de travail, la convention collective ou le règlement intérieur prévoient des dispositions plus avantageuses, elles peuvent remplacer le congé de maternité de 14 semaines. [S1][S2]

Original runtime state: ANSWER_ACCEPTED. Review: FAIL: annual leave wrongly treated as an alternative maternity benefit.
Prefill: 965; emitted: 1231; reasoning partition: 1025; host wall: 51.439s.

### Actual selected sources

[S1] Article 152

ARTICLE 152

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.


Canonical SHA-256: 0251cb65c0c347a15d9aef7063e00309a67a48580530d797a43531d0e689598a

[S2] Article 231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA-256: 86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

[S3] Article 161

ARTICLE 161

Pendant une période de douze mois courant à compter de la date de la reprise du travail après l'accouchement, la mère salariée a droit quotidiennement, pour allaiter son enfant, durant les heures de travail, à un repos spécial, rémunéré comme temps de travail, d'une demi-heure le matin et d'une demi-heure l'après-midi. Cette heure est indépendante des périodes de repos appliquées à l'entreprise. La mère salariée peut, en accord avec son employeur, bénéficier de l'heure réservée à l'allaitement à tout moment pendant les jours de travail.


Canonical SHA-256: 03cd46a28cfcbb59edf518db1946217f0078735e6ef82d1ab3f8e2013e63db9a

## smoke-focused-0001

Pour une salariée dont la grossesse est attestée médicalement, les quatorze semaines de congé de maternité empêchent-elles une durée contractuelle plus favorable ?

### Actual completed answer

Non, les quatorze semaines de congé de maternité ne prévalent pas nécessairement sur une durée contractuelle plus favorable. [S1]

Selon l'article 152 du Code du travail [S1], la salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Cela signifie que si le contrat de travail, la convention collective ou le règlement intérieur prévoient une durée de congé de maternité supérieure à 14 semaines, cette durée plus favorable s'applique. [S1]

Original runtime state: ANSWER_ACCEPTED. Review: PASS development source review: correct maternity rule and favourable provisions.
Prefill: 527; emitted: 565; reasoning partition: 425; host wall: 24.079s.

### Actual selected sources

[S1] Article 152

ARTICLE 152

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.


Canonical SHA-256: 0251cb65c0c347a15d9aef7063e00309a67a48580530d797a43531d0e689598a

## pilot-focused-FR01-0001

Comparez la durée d'essai d'un ouvrier et d'un cadre en CDI. Peut-on renouveler l'essai et prévoir des périodes plus courtes ?

### Actual completed answer

La durée d'essai en CDI diffère selon le statut du salarié. Les cadres bénéficient d'une période de trois mois, tandis que les ouvriers en CDI ont une période de quinze jours [S1]. La période d'essai peut être renouvelée une seule fois [S1]. Des périodes plus courtes que celles mentionnées peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur [S1].

Original runtime state: ANSWER_ACCEPTED. Review: PASS development source review: probation categories, renewal and shorter periods.
Prefill: 656; emitted: 973; reasoning partition: 879; host wall: 38.872s.

### Actual selected sources

[S1] Article 14

ARTICLE 14

1. La période d'essai en ce qui concerne les contrats à durée indéterminée est fixée à : - trois mois pour les cadres et assimilés ; - un mois et demi pour les employés ; - quinze jours pour les ouvriers. La période d'essai peut être renouvelée une seule fois.
2. La période d'essai en ce qui concerne les contrats à durée déterminée ne peut dépasser : - une journée au titre de chaque semaine de travail dans la limite de deux semaines lorsqu'il s'agit de contrats d'une durée inférieure à six mois ; - un mois lorsqu'il s'agit de contrats d'une durée supérieure à six mois. Des périodes d'essai inférieures à celles mentionnées ci-dessus peuvent être prévues par le contrat de travail, la convention collective ou le règlement intérieur.


Canonical SHA-256: b62b34a43c8c0cd4e192024c5fa469e090059765e5635995e7edc2438647886e

## pilot-focused-FR12-0001

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

### Actual completed answer

La durée annuelle normale dans les activités agricoles est fixée à 2496 heures par année [S1]. Les extraits ne fournissent pas de durée hebdomadaire agricole précise ; la durée est répartie selon les besoins des cultures avec une durée journalière déterminée par l'autorité gouvernementale compétente [S1].

Original runtime state: ANSWER_ACCEPTED. Review: Requested core correct; strict completeness FAIL: extra daily-authority clause omits consultation.
Prefill: 714; emitted: 594; reasoning partition: 526; host wall: 27.503s.

### Actual selected sources

[S1] Article 184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.


Canonical SHA-256: 934de26c8170f80644b38bd41d6b39a27ade9174d6000aca92962966433c677a

## pilot-focused-FR14-0001

Expliquez l'augmentation du congé annuel liée à cinq années de service, continues ou non, et son plafond total. Quel est ensuite le délai de prescription d'une demande d'indemnité de congé selon ces extraits ?

### Actual completed answer

Conclusion : D'après les sources fournies, l'augmentation du congé annuel liée à cinq années de service (continue ou non) est de 1,5 jour de travail effectif par période entière, sans que cette augmentation ne puisse porter la durée totale du congé à plus de trente jours de travail effectif [S1]. Le délai de prescription d'une demande d'indemnité de congé n'est pas mentionné dans les extraits fournis [S1][S2].

Explication des points demandés :

- **Augmentation liée à cinq années de service** : Le congé annuel payé est augmenté à raison d'un jour et demi de travail effectif par période entière, continue ou non, après cinq années de service [S1]. Cette augmentation s'applique quel que soit le caractère continu du service [S1].

- **Plafond total** : L'augmentation ne peut pas porter la durée totale du congé à plus de trente jours de travail effectif [S1]. Ce plafond s'applique au total du congé annuel, et non à l'augmentation elle-même [S1].

- **Délai de prescription** : Les extraits ne contiennent aucune information concernant le délai de prescription d'une demande d'indemnité de congé. Cette information n'est pas disponible dans les sources fournies [S1][S2].

Original runtime state: OUTPUT_REJECTED. Review: Semantic/source review PASS; original OUTPUT_REJECTED due to a non-claim heading. New validation replay accepts unchanged text.
Prefill: 776; emitted: 1015; reasoning partition: 723; host wall: 41.329s.

### Actual selected sources

[S1] Article 232

ARTICLE 232

La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.


Canonical SHA-256: b389c29025657e8590668c356d15c1dbd8fd6d849a1ce722d42f65b6aab58b98

[S2] Article 231

ARTICLE 231

Sauf dispositions plus favorables du contrat de travail, de la convention collective de travail, du règlement intérieur ou des usages, tout salarié a droit, après six mois de service continu dans la même entreprise ou chez le même employeur, à un congé annuel payé dont la durée est fixée comme suit :
1. un jour et demi de travail effectif par mois de service ;
2. deux jours de travail effectif par mois de service pour les salariés âgés de moins de dix-huit ans.


Canonical SHA-256: 86fd186ff79ce0c0c122867bd96d381394f5b94177c125342ee0911df5683c20

## Independent review worksheet

| Focused case | Correctness | Completeness | Citation support | Material error? | Notes |
|---|---|---|---|---|---|
| FR02 | | | | | |
| FR01 | | | | | |
| FR12 | | | | | |
| FR14 | | | | | |

Judge against the actual sources and requested parts, not a target answer string. Keep findings about a missing qualifier, an invented claim and a formatting rejection separate.