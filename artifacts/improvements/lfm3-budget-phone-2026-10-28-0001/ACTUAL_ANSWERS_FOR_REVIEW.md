# Higher-budget host and phone: actual finals and sources

Native generation diagnostic, not full APK/RAG acceptance. Source selection is replayed from the frozen actual retriever output. Structural success is not semantic approval.

## host-FR12-4096-0001

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

En résumé, l'article 184 du Code du travail (en vigueur le 26 octobre 2011) fixe pour les activités agricoles une **durée normale de travail annuelle de 2 496 heures** [S1] (U1 [S1]). Le texte précise que cette durée est répartie par périodes selon les nécessités des cultures et suit une **durée journalière déterminée par l'autorité gouvernementale compétente**, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives. Il ne mentionne pas de valeur exacte de durée hebdomadaire agricole ; seule la répartition quotidienne est définie par l'autorité. Par conséquent, **l'extrait ne fournit pas de durée hebdomadaire précise pour le secteur agricole**.

**Points clés tirés de [S1] :**
- Durée annuelle normale agricole : 2 496 heures/an (U1 [S1]).
- Répartition journalière : déterminée par l'autorité gouvernementale compétente, sans nombre fixe indiqué.
- Heures hebdomadaires précises : non spécifiées ; la seule mention de heures par semaine concerne les activités non agricoles (44 h/semaine) [S1].
- Exceptions/conditions : La réduction de 2 700 à 2 496 heures dans l'année n'entraîne aucune diminution du salaire [S1]. Les modalités d'application sont fixées par voie réglementaire après la même consultation des organisations professionnelles et syndicales.

EOS complete: True; emitted: 2538; reasoning including closer: 2220; wall: 81.308s.

### Actual retriever-selected sources

[S1] article 184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.


## host-NR14-4096-0001

كم يوما من العطلة السنوية يستحق عن كل شهر أجير أتم الثامنة عشرة وقضى سبعة أشهر متصلة في نفس المقاولة؟

بناءً على المادة 231 في مدونة الشغل (المستند S1): يستحق كل أجير الذي قضى **ستة أشهر متصلة** من الشغل في نفس المقاولة عطلة سنوية مؤدى عنها، وتحدد مدتها كالتالي:

- **يوم ونصف يوم** من أيام الشغل الفعلي عن كل شهر من الشغل.  
- ويُضاف **يومان** فقط للأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

بما أن الجهة **أتم الثامنة عشرة** (أي تجاوز عمرها العشرين) وقضى **سبعة أشهر متصلة** في نفس المقاولة، فإن شرط ستة أشهر متصلة متحقق، وعمره فوق الحد المطلوب. لذلك، بالنسبة لكل شهر من شغله يستحق:

> **يوم ونصف يوم (1.5 يوم)** من أيام الشغل الفعلي.

[S1]

EOS complete: True; emitted: 3136; reasoning including closer: 2949; wall: 85.888s.

### Actual retriever-selected sources

[S1] article 231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

## phone-FR12-2048-0001

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

En résumé, selon l'article 184 du Code du travail (en vigueur à la date indiquée), la durée normale de travail annuelle dans les activités agricoles est fixée à **2496 heures** par an [S1]. L'extrait ne fournit pas de durée hebdomadaire agricole précise ; il indique que cette durée se répartit en périodes selon les nécessités des cultures et qu'elle repose sur une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives [S1]. Par conséquent, aucune valeur fixe de heures par semaine pour le secteur agricole n'est mentionnée dans ce passage.

Ainsi, la durée annuelle normale pour les activités agricoles est de 2496 heures, tandis que la durée hebdomadaire précise n'est pas précisée ; elle dépend d'une détermination administrative et doit être négociée avec les autorités compétentes [S1].

EOS complete: True; emitted: 1323; reasoning including closer: 1122; wall: 92.578s.

### Actual retriever-selected sources

[S1] article 184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.


## phone-FR12-4096-0001

Dans les activités agricoles, quelle durée annuelle normale est prévue et les extraits donnent-ils aussi une durée hebdomadaire agricole précise ?

En résumé, selon l'article 184 du Code du travail (en vigueur à la date indiquée), la durée normale de travail annuelle dans les activités agricoles est fixée à **2496 heures** par an [S1]. L'extrait ne fournit pas de durée hebdomadaire agricole précise ; il indique que cette durée se répartit en périodes selon les nécessités des cultures et qu'elle repose sur une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives [S1]. Par conséquent, aucune valeur fixe de heures par semaine pour le secteur agricole n'est mentionnée dans ce passage.

Ainsi, la durée annuelle normale pour les activités agricoles est de 2496 heures, tandis que la durée hebdomadaire précise n'est pas précisée ; elle dépend d'une détermination administrative et doit être négociée avec les autorités compétentes [S1].

EOS complete: True; emitted: 1323; reasoning including closer: 1122; wall: 89.936s.

### Actual retriever-selected sources

[S1] article 184

ARTICLE 184

Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.

