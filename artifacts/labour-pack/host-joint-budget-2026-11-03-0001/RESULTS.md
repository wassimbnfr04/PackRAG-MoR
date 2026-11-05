# Evidence and reasoning budget experiment

Two seen compound questions from the frozen French development set. The host used pinned LFM2.5, Granite and automatic retrieval. For each evidence set, the reasoning cap was the only changed request field. The total generation cap was 1,536 and the server context was 6,144. The harness bypassed admission and used retrieval rank order. Top four had a 1,536 prefill and 1,200 evidence ceiling. Top six had a 2,560 prefill and 2,100 evidence ceiling. All prompt lengths include the template and instructions. The reasoning count includes the closing token. Final counts include the terminal token when returned by the runtime.

| Case | Chunks | Prompt / evidence | Required articles present | Reasoning cap | Actual reasoning / emitted | Validator | Host model seconds |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: |
| DEV-051-fr | 4 | 1128 / 720 | [53] | 256 | 257 / 268 | INSUFFICIENT_EVIDENCE | 26.8 |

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
