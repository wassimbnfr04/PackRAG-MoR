# Host generation and source review

Four development probes, no target answer strings or article passages inserted into the prompt by the harness. The explicit question includes an article number as a user would type it. Other questions use ordinary wording. The generator is hash-pinned LFM2.5 on the existing Windows CPU research backend. Granite and the actual PackRAG retrieval path supply evidence. This is a source-text review, with no independent legal review or device run.

Runs 0001 and 0002 could not complete the local server startup in the sandbox. Runs 0003 through 0005 use local execution with loopback access. Run 0003 uses the QUOTES profile and focused admission with a host-validated schema 1.0 projection. Run 0004 uses the schema 1.1 French-source projection and existing grounded profile with the 256-token reasoning cap, retaining focused admission. Run 0005 changes admission to the existing experimental coverage v2 profile. The Android source requires schema 1.0 and an English generator representation. No product or APK change was made.

## Run 0003

### explicit / NO_ELIGIBLE_GENERATOR_REPRESENTATION

Selon l’article 152, quelle est la durée du congé de maternité ?

Top retrieved articles in order — 152, 154, 156, 164, 243, 239

No model call.

### natural / NO_RELEVANT_EVIDENCE

Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l’indemnité de licenciement ?

Top retrieved articles in order — 52, 266, 252, 53, 59, 231

No model call.

### compound / NO_RELEVANT_EVIDENCE

Quelles sont la condition d’ancienneté et les tranches du barème de l’indemnité de licenciement en CDI ?

Top retrieved articles in order — 53, 55, 59, 78, 52, 351

No model call.

### unsupported / NO_RELEVANT_EVIDENCE

Quel est le code Wi-Fi du bâtiment du ministère ? 

Top retrieved articles in order — 330, 366, 335, 584, 282, 149

No model call.

## Run 0004

### explicit / QUOTES_ONLY

Selon l’article 152, quelle est la durée du congé de maternité ?

Top retrieved articles in order — 152, 154, 156, 164, 243, 239

**S1 / Article 152**

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**Exact model final**

```text
ANSWER:
Selon l'article 152, la durée du congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S1]
QUOTES:
U1 [S1]
```

**Source review.** Correct on fourteen weeks and the more-favourable terms exception. The explanation omitted pregnancy attested by a medical certificate. The runtime returned the source quote instead of accepting the explanation.
Emitted 319 tokens including 257 in the reasoning partition. Host generation wall time 18.5s.

### natural / NO_RELEVANT_EVIDENCE

Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l’indemnité de licenciement ?

Top retrieved articles in order — 52, 266, 252, 53, 59, 231

No model call.

### compound / NO_RELEVANT_EVIDENCE

Quelles sont la condition d’ancienneté et les tranches du barème de l’indemnité de licenciement en CDI ?

Top retrieved articles in order — 53, 55, 59, 78, 52, 351

No model call.

### unsupported / NO_RELEVANT_EVIDENCE

Quel est le code Wi-Fi du bâtiment du ministère ? 

Top retrieved articles in order — 330, 366, 335, 584, 282, 149

No model call.

## Run 0005

### explicit / QUOTES_ONLY

Selon l’article 152, quelle est la durée du congé de maternité ?

Top retrieved articles in order — 152

**S1 / Article 152**

La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**Exact model final**

```text
ANSWER:
Selon l'article 152, la durée du congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S1]
QUOTES:
U1 [S1]
```

**Source review.** Correct on fourteen weeks and the more-favourable terms exception. The explanation omitted pregnancy attested by a medical certificate. The runtime returned the source quote instead of accepting the explanation.
Emitted 319 tokens including 257 in the reasoning partition. Host generation wall time 17.7s.

### natural / ANSWER_ACCEPTED

Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l’indemnité de licenciement ?

Top retrieved articles in order — 52

**S1 / Article 52**

Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité, en cas de licenciement après six mois de travail dans la même entreprise quels que soient le mode de rémunération et la périodicité du paiement du salaire.

**Exact model final**

```text
ANSWER:
Un salarié en CDI a droit à l'indemnité de licenciement après six mois de travail dans la même entreprise [S1]
QUOTES:
U1 [S1]
```

**Source review.** Correct and sufficient for the question. Article 52 says six months in the same enterprise and the answer preserved both. The article also says the mode and frequency of payment do not change eligibility, which the question did not ask about.
Emitted 302 tokens including 257 in the reasoning partition. Host generation wall time 17.9s.

### compound / OUTPUT_REJECTED

Quelles sont la condition d’ancienneté et les tranches du barème de l’indemnité de licenciement en CDI ?

Top retrieved articles in order — 53

**S1 / Article 53**

Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**Exact model final**

```text
ANSWER:
La condition d'ancienneté pour l'indemnité de licenciement en CDI est basée sur le nombre d'années ou de fractions d'années de travail effectif. [S1]
Les tranches du barème sont les suivantes - 96 heures de salaire pour les cinq premières années d'ancienneté ; [S1]
- 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; [S1]
- 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; [S1]
- 240 heures de salaire pour la période d'ancienneté dépassant 15 ans ; [S1]
Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur . [S1]
Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles . [S1]
QUOTES:
U1 [S1]
U1 [S1]
```

**Source review.** Article 53 supports all four rates and brackets. Article 52 was missing from the selected context. The answer conflated how the amount is calculated with eligibility and omitted six months in the same enterprise. The validator also rejected the duplicate U1 reference.
Emitted 518 tokens including 257 in the reasoning partition. Host generation wall time 29.0s.

### unsupported / INSUFFICIENT_EVIDENCE

Quel est le code Wi-Fi du bâtiment du ministère ? 

Top retrieved articles in order — 330

**S1 / Article 330**

Les conditions d'équipement des locaux réservés au service médical du travail sont fixées par l'autorité gouvernementale chargée du travail, que les visites aient lieu dans l'entreprise ou dans un centre commun à plusieurs entreprises.

**Exact model final**

```text
INSUFFICIENT_EVIDENCE
```

**Source review.** Correct abstention. The supplied article does not contain a Wi-Fi code.
Emitted 266 tokens including 257 in the reasoning partition. Host generation wall time 16.0s.
