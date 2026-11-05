# French Labour Code budget benchmark

24 distinct development questions and 36 host calls. The 12 hard cases were paired. The two partial questions were written for this benchmark and the other questions came from the existing frozen development set. The first harness attempt failed before inference because it lacked the PROFILE import. This completed run used the pinned model and Granite with automatic retrieval in rank order and bypassed production admission. It used a 6,144-token server context. The six-source condition extended the grammar in the harness only. Both configurations used the same maximum of four citations per claim and four quote references per answer. Oversized prompts dropped whole chunks from the end of the ranked list.

The 3,072 output cap was a gated replay for hard cases that exhausted 1,536 in the wider setting. No case hit the gate, so this benchmark compares retrieval and reasoning bundles at a fixed output cap. Those two variables change together in the paired comparison.

| Cohort | Complete article coverage | Auto accepted | Manual pass / qualified / fail | Median prompt | Median emitted | Max emitted | Median inference s |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Four chunks and 256 reasoning, all | 15/20 | 7/24 | 4 / 6 / 14 | 1201 | 513 | 719 | 34.6 |
| Four chunks and 256 reasoning, hard | 7/12 | 3/12 | 0 / 1 / 11 | 1299 | 617.5 | 719 | 39.9 |
| Six chunks and 512 reasoning, hard | 9/12 | 2/12 | 0 / 2 / 10 | 1692 | 739.5 | 941 | 52.7 |

Manual pass means correct, complete and usable. Qualified means the main answer or partial-answer behavior was useful but had citation, relevance, presentation or completeness problems. The four manual passes are unsupported questions that correctly abstained.

## DEV-001-fr with up to 4 chunks

Quels employeurs et activités relèvent du champ d'application du code du travail ?

Expected articles [1]. Actual articles [1, 113, 6, 105]. Prompt 1061 tokens, evidence 664, reasoning 257 including its closing token, emitted 268.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment fail. Article 1 was present but the model abstained.

**S1**
Les dispositions de la présente loi s'appliquent aux personnes liées par un contrat de travail quels que soient ses modalités d'exécution, la nature de la rémunération et le mode de son paiement qu'il prévoit et la nature de l'entreprise dans laquelle il s'exécute, notamment les entreprises industrielles, commerciales, artisanales et les exploitations agricoles et forestières et leurs dépendances. Elles s'appliquent également aux entreprises et établissements à caractère industriel, commercial ou agricole relevant de l'Etat et des collectivités locales, aux coopératives, sociétés civiles, syndicats, associations et groupements de toute nature. Les dispositions de la présente loi s'appliquent également aux employeurs exerçant une profession libérale, au secteur des services et, de manière générale, aux personnes liées par un contrat de travail dont l'activité ne relève d'aucune de celles précitées.

**S2**
Les dispositions de la convention collective de travail contractée par l'employeur s'appliquent aux contrats de travail conclus par lui. Dans chaque entreprise ou établissement compris dans le champ d'application d'une convention collective de travail, les dispositions de cette convention s'imposent, sauf dispositions plus favorables pour les salariés dans leurs contrats de travail.

**S3**
Est considérée comme salariée toute personne qui s'est engagée à exercer son activité professionnelle sous la direction d'un ou plusieurs employeurs moyennant rémunération, quels que soient sa nature et son mode de paiement. Est considérée comme employeur, toute personne physique ou morale, privée ou publique, qui loue les services d'une ou plusieurs personnes physiques.

**S4**
12. les affaires sociales.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-009-fr with up to 4 chunks

Pour une nouvelle entreprise hors agriculture, comment un CDD peut-il devenir un CDI ?

Expected articles [17]. Actual articles [17, 441, 209, 8]. Prompt 1347 tokens, evidence 949, reasoning 257 including its closing token, emitted 657.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment qualified. Correct one-year term and one renewal with conversion on continuation. Repeats itself and cites irrelevant sources on every claim.

**S1**
Lors de l'ouverture d'une entreprise pour la première fois ou d'un nouvel établissement au sein de l'entreprise ou lors du lancement d'un nouveau produit pour la première fois, dans les secteurs autres que le secteur agricole, il peut être conclu un contrat de travail à durée déterminée pour une période maximum d'une année renouvelable une seule fois. Passée cette période, le contrat devient dans tous les cas à durée indéterminée. Toutefois, le contrat conclu pour une durée maximum d'une année devient un contrat à durée indéterminée lorsqu'il est maintenu au-delà de sa durée. Dans le secteur agricole, le contrat de travail à durée déterminée peut être conclu pour une durée de six mois renouvelable à condition que la durée des contrats conclus ne dépasse pas deux ans. Le contrat devient par la suite à durée indéterminée.

**S2**
Tout salarié qui n'a pas été inscrit sur les listes électorales peut demander son inscription dans le délai de huit jours qui suit l'affichage des listes électorales. Tout salarié déjà inscrit peut réclamer dans le même délai, soit l'inscription d'un électeur omis, soit la radiation d'une personne indûment inscrite.

**S3**
L'autorisation est accordée conformément à la procédure prévue à l'article 208 ci-dessus et selon les exigences économiques et concurrentielles de l'établissement, lorsque la dérogation prévue audit article a pour effet un recrutement de salariés en nombre suffisant permettant d'assurer l'application de la nouvelle organisation du travail dans l'établissement.

**S4**
Au sens de la présente loi, sont considérés comme salariés travaillant à domicile, ceux qui satisfont aux conditions suivantes et ce, sans qu'il y ait lieu de rechercher s'il existe ou s'il n'existe pas entre eux et leur employeur un lien de subordination juridique, s'ils travaillent ou ne travaillent pas sous la surveillance immédiate et habituelle de leur employeur, si le local où ils travaillent et l'outillage qu'ils emploient leur appartiennent ou non, s'ils fournissent, en même temps que le travail, tout ou partie des matières premières qu'ils emploient lorsque ces matières leur sont vendues par un donneur d'ouvrage qui acquiert ensuite l'objet fabriqué ou leur sont livrées par un fournisseur indiqué par le donneur d'ouvrage auprès duquel les salariés sont tenus de s'approvisionner ou s'ils se procurent eux-mêmes ou non les fournitures accessoires :
1. être chargés soit directement, soit par un intermédiaire d'exécuter un travail, moyennant une rémunération, pour le compte d'une ou plusieurs des entreprises visées à l'article premier ci-dessus ;
2. travailler soit seuls, soit avec un seul assistant ou avec leurs conjoints ou leurs enfants non-salariés.

```text
ANSWER:
Pour une nouvelle entreprise hors agriculture, un CDD peut devenir un CDI en respectant les conditions du Code du travail. [S1][S2][S3][S4]
Dans les secteurs autres que l'agricole, un contrat de travail à durée déterminée peut être conclu pour une période maximale d'une année renouvelable une seule fois. [S1][S2][S3][S4]
Après cette période, le contrat devient dans tous les cas à durée indéterminée. [S1][S2][S3][S4]
Si le contrat est maintenu au-delà de sa durée, il devient par la suite à durée indéterminée. [S1][S2][S3][S4]
Dans le secteur agricole, le contrat de travail à durée déterminée peut être conclu pour une durée de six mois renouvelable à condition que la durée des contrats conclus ne dépasse pas deux ans. [S1][S2][S3][S4]
Le contrat conclu pour une durée maximum d'une année devient un contrat à durée indéterminée lorsqu'il est maintenu au-delà de sa durée. [S1][S2][S3][S4]
Toutefois, le contrat conclu pour une durée maximum d'une année devient un contrat à durée indéterminée lorsqu'il est maintenu au-delà de sa durée. [S1][S2][S3][S4]
Le contrat de travail à durée déterminée peut être conclu pour une période maximum d'une année renouvelable une seule fois. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-020-fr with up to 4 chunks

Les sanctions pour faute non grave doivent-elles être appliquées progressivement ?

Expected articles [38]. Actual articles [37, 61, 38]. Prompt 915 tokens, evidence 519, reasoning 257 including its closing token, emitted 451.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment qualified. Correctly states progressive discipline and the yearly exhaustion rule. Missing supporting quotes and adds details outside the asked yes-or-no.

**S1**
L'employeur peut prendre l'une des sanctions disciplinaires suivantes à l'encontre du salarié pour faute non grave:
1. l'avertissement;
2. le blâme;
3. un deuxième blâme ou la mise à pied pour une durée n'excédant pas huit jours;
4. un troisième blâme ou le transfert à un autre service ou, le cas échéant, à un autre établissement, le lieu de résidence du salarié étant pris en considération. Les dispositions de l'article 62 ci-dessous sont applicables aux sanctions prévues aux 3° et 4° du présent article.

**S2**
En cas de faute grave, le salarié peut être licencié sans préavis ni indemnité ni versement de dommages-intérêts.

**S3**
L'employeur applique les sanctions disciplinaires graduellement. Lorsque les sanctions disciplinaires sont épuisées dans l'année, l'employeur peut procéder au licenciement du salarié. Dans ce cas, le licenciement est considéré comme justifié.

```text
ANSWER:
Oui, les sanctions pour faute non grave doivent être appliquées progressivement. [S1][S3]
L'employeur peut prendre l'une des sanctions disciplinaires suivantes pour faute non grave, selon une gradation progressive [S1][S3]
Ces sanctions incluent l'avertissement, le blâme, un deuxième blâme ou la mise à pied (jusqu'à 8 jours), et un troisième blâme ou transfert de service [S1]
Lorsque les sanctions disciplinaires sont épuisées dans l'année, l'employeur peut procéder au licenciement [S3][S1][S2]
Le licenciement est considéré comme justifié dans ce cas [S3][S1][S2]
QUOTES:
U1 [S1]
U2 [S1]
U3 [S1]
U4 [S1]
```

## DEV-026-fr with up to 4 chunks

Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l'indemnité de licenciement ?

Expected articles [52]. Actual articles [52, 266, 252, 53]. Prompt 1155 tokens, evidence 747, reasoning 257 including its closing token, emitted 520.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment fail. Correctly gives six months and then contradicts it with one month from a different entitlement.

**S1**
Le salarié lié par un contrat de travail à durée indéterminée a droit à une indemnité, en cas de licenciement après six mois de travail dans la même entreprise quels que soient le mode de rémunération et la périodicité du paiement du salaire.

**S2**
Lorsqu'un salarié est victime d'un accident du travail, s'il cesse, une fois sa blessure consolidée, d'être occupé dans l'entreprise au service de laquelle il travaillait lors de son accident, le paiement de l'indemnité compensatrice de congé est effectué en même temps que le dernier versement de l'indemnité journalière conformément à la législation en vigueur en matière d'accidents du travail et de maladies professionnelles.

**S3**
Le salarié qui justifie avoir été occupé chez le même employeur ou dans la même entreprise pendant une période équivalente à un minimum d'un mois de travail, a droit, en cas de rupture de son contrat, à une indemnité compensatrice de congé correspondant, suivant le cas, à un jour et demi ou deux jours par mois entier de travail tel que défini à l'article 238.

**S4**
Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

```text
ANSWER:
Le salarié en CDI a droit à l'indemnité de licenciement après six mois de travail dans la même entreprise [S1]
Le droit à l'indemnité de licenciement s'applique après six mois de travail dans la même entreprise [S1][S3][S4][S2]
La durée minimale requise est un mois de travail chez le même employeur ou dans la même entreprise [S3][S1][S4][S2]
L'indemnité de licenciement est calculée en fonction de l'ancienneté (96 heures pour 5 ans, 144 heures pour 6-10 ans, etc. [S4]
Le mode de rémunération et la périodicité du paiement du salaire ne sont pas des critères déterminants [S1][S2][S3][S4]
Le montant dépend de l'ancienneté et peut être amélioré par le contrat de travail ou la convention collective [S4][S3][S1][S2]
QUOTES:
U1 [S1]
U3 [S3]
U4 [S4]
U2 [S2]
```

## DEV-030-fr with up to 4 chunks

Comment notifier la décision de licenciement et qui doit justifier le motif ?

Expected articles [63]. Actual articles [63, 64, 65, 160]. Prompt 1140 tokens, evidence 744, reasoning 257 including its closing token, emitted 506.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Omits delivery in person against receipt or registered mail with acknowledgment. Makes the abandonment burden unconditional.

**S1**
La décision des sanctions disciplinaires prévues à l'article 37 ci- dessus ou la décision de licenciement est remise au salarié intéressé en mains propres contre reçu ou par lettre recommandée avec accusé de réception, dans un délai de 48 heures suivant la date à laquelle la décision précitée a été prise. La justification du licenciement par un motif acceptable incombe à l'employeur. De même, il doit prouver, lorsqu'il le prétend, que le salarié a abandonné son poste.

**S2**
Une copie de la décision de licenciement ou de la lettre de démission est adressée à l'agent chargé de l'inspection du travail. La décision de licenciement doit comporter les motifs justifiant le licenciement du salarié, la date à laquelle il a été entendu et être assortie du procès-verbal visé à l'article 62 ci-dessus. Le tribunal ne peut connaître que des motifs mentionnés dans la décision de licenciement et des circonstances dans lesquelles elle a été prise.

**S3**
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. Le délai précité doit être mentionné dans la décision de licenciement visée à l'article 63 ci-dessus.

**S4**
Si un licenciement est notifié à la salariée avant qu'elle atteste de sa grossesse par certificat médical, elle peut, dans un délai de 15 jours à compter de la notification du licenciement, justifier de son état par l'envoi, à l'employeur, d'un certificat médical par lettre recommandée avec accusé de réception. Le licenciement se trouve de ce fait annulé, sous réserve des dispositions du 2e alinéa de l'article 159. Les dispositions des deux articles précédents ne font pas obstacle à l'échéance du contrat de travail à durée déterminée.

```text
ANSWER:
La décision de licenciement doit être notifiée au salarié dans un délai de 48 heures [S1][S2][S3][S4]
L'employeur est responsable de justifier le motif du licenciement [S1]
La décision de licenciement doit comporter les motifs justifiant le licenciement du salarié [S2]
Le tribunal ne peut connaître que des motifs mentionnés dans la décision de licenciement [S2]
La décision de licenciement doit être adressée à l'agent chargé de l'inspection du travail [S2]
Le délai pour porter l'action en justice devant le tribunal est de 90 jours à compter de la réception par le salarié [S3]
Si un licenciement est notifié avant qu'elle atteste de sa grossesse, elle peut justifier son état dans un délai de 15 jours [S4]
L'employeur doit prouver que le salarié a abandonné son poste [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-040-fr with up to 4 chunks

À partir de quel âge un mineur peut-il être admis au travail ?

Expected articles [143]. Actual articles [143, 145, 526, 147]. Prompt 1200 tokens, evidence 805, reasoning 257 including its closing token, emitted 562.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment qualified. Correct age of fifteen completed years with Article 143. Adds formatting chatter and blanket citations.

**S1**
Les mineurs ne peuvent être employés ni être admis dans les entreprises ou chez les employeurs avant l'âge de quinze ans révolus .

**S2**
Aucun mineur de moins de 18 ans ne peut, sans autorisation écrite préalablement remise par l'agent chargé de l'inspection du travail pour chaque mineur et après consultation de son tuteur, être employé à titre de salarié comme comédien ou interprète dans les spectacles publics faits par les entreprises dont la liste est fixée par voie réglementaire . L'agent chargé de l'inspection du travail peut procéder au retrait de l'autorisation précédemment délivrée soit à son initiative ou à l'initiative de toute personne habilitée à cet effet.

**S3**
Tout salarié qui atteint l'âge de soixante ans doit être mis à la retraite. Toutefois, il peut continuer à être occupé après cet âge par arrêté de l'autorité gouvernementale chargée du travail sur demande de l'employeur et avec le consentement du salarié. L'âge de la retraite est fixé à cinquante-cinq ans pour les salariés du secteur minier qui justifient avoir travaillé au fond des mines pendant cinq années au moins. En ce qui concerne les salariés qui, à l'âge de soixante ans ou de cinquante-cinq ans, ne peuvent justifier de la période d'assurance fixée par l'article 53 du dahir portant loi n° 1-72-184 du 15 joumada Il 1392 (27 juillet 1972) relatif au régime de sécurité sociale, l'âge de la retraite indiqué ci-dessus est porté à la date à laquelle le salarié totalise cette période d'assurance.

**S4**
Il est interdit à toute personne de faire exécuter par des mineurs de moins de 18 ans des tours de force périlleux, des exercices d'acrobatie, de contorsion ou de leur confier des travaux comportant des risques sur leur vie, leur santé ou leur moralité. Il est également interdit à toute personne pratiquant les professions d'acrobate, saltimbanque, montreur d'animaux, directeur de cirque ou d'attractions foraines, d'employer dans ses représentations des mineurs âgés de moins de 16 ans.

```text
ANSWER:
Un mineur ne peut être admis au travail qu'à partir de l'âge de quinze ans révolus [S1]
Le Code du travail stipule explicitement que les mineurs ne peuvent être employés ni être admis dans les entreprises ou chez les employeurs avant l'âge de quinze ans révolus [S1]
Cette règle s'applique de manière générale à l'admission au travail pour les mineurs [S1][S2][S4][S3]
Notez que certains articles mentionnent des restrictions supplémentaires pour les mineurs dans des métiers spécifiques (moins de 18 ans pour certains rôles, moins de 16 ans pour certaines professions), mais l'âge minimum général d'admission reste de 15 ans [S1][S2][S4][S3]
INSUFFICIENT_EVIDENCE - Wait, I need to reconsider. [S1][S2][S3][S4]
The evidence clearly states that minors cannot be employed or admitted before 15 years old. [S1][S2][S3][S4]
ANSWER from the verified evidence shows that minors cannot be admitted to work before the age of 15 years. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-049-fr with up to 4 chunks

Donnez les durées d'essai en CDI et la règle de préavis si l'essai cesse après une semaine.

Expected articles [13, 14]. Actual articles [13, 14, 502, 49]. Prompt 1324 tokens, evidence 917, reasoning 257 including its closing token, emitted 719.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Correct ordinary periods but omits the gross-misconduct exception during trial and repeats lines.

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

## DEV-049-fr with up to 6 chunks

Donnez les durées d'essai en CDI et la règle de préavis si l'essai cesse après une semaine.

Expected articles [13, 14]. Actual articles [13, 14, 502, 49, 80, 50]. Prompt 1711 tokens, evidence 1304, reasoning 473 including its closing token, emitted 641.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Correct ordinary periods but again omits the gross-misconduct exception and does not quote Article 13.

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

**S5**
Les contrats définis à l'article 79 ci-dessus doivent être établis par écrit. Ils sont, au choix des parties, d'une durée déterminée ou indéterminée. Les parties doivent, dans ce dernier cas, stipuler un délai de préavis fixé en vertu de la convention collective de travail, du règlement intérieur ou des usages sans être inférieur dans tous les cas à la durée fixée dans l'article 43 ci-dessus. Il peut être stipulé une période d'essai dont la durée ne peut être supérieure à six mois.

**S6**
Les absences sont fixées d'un commun accord entre l'employeur et le salarié et, le cas échéant, alternativement au gré, une fois du salarié, une fois de l'employeur. Le droit de s'absenter prend fin dès que le salarié trouve un nouvel emploi, ce dont il doit aviser l'employeur sous peine d'interruption du préavis. Il en est de même, lorsque le salarié cesse de consacrer les absences à la recherche d'un emploi.

```text
ANSWER:
La période d'essai en CDI est de trois mois pour les cadres et assimilés, d'un mois et demi pour les employés, et de quinze jours pour les ouvriers [S2][S3][S4][S5]
Si l'essai cesse après au moins une semaine de travail, la rupture ne peut avoir lieu qu'en donnant un délai de préavis de deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine, ou de huit jours avant la rupture s'il est payé au mois [S1][S5][S6][S3]
QUOTES:
U2 [S2]
U5 [S3]
U6 [S3]
U7 [S3]
```

## DEV-050-fr with up to 4 chunks

Pour une faute non grave, quelles sanctions graduelles sont prévues et quand faut-il appliquer l'audition mentionnée ?

Expected articles [37, 38, 62]. Actual articles [37, 39]. Prompt 1357 tokens, evidence 952, reasoning 257 including its closing token, emitted 684.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Articles 38 and 62 absent. Draft guesses hearing rules and misreads the transfer qualification.

**S1**
L'employeur peut prendre l'une des sanctions disciplinaires suivantes à l'encontre du salarié pour faute non grave:
1. l'avertissement;
2. le blâme;
3. un deuxième blâme ou la mise à pied pour une durée n'excédant pas huit jours;
4. un troisième blâme ou le transfert à un autre service ou, le cas échéant, à un autre établissement, le lieu de résidence du salarié étant pris en considération. Les dispositions de l'article 62 ci-dessous sont applicables aux sanctions prévues aux 3° et 4° du présent article.

**S2**
Sont considérées comme fautes graves pouvant provoquer le licenciement du salarié:
1. le délit portant atteinte à l'honneur, à la confiance ou aux bonnes mœurs ayant donné lieu à un jugement définitif privatif de liberté;
2. la divulgation d'un secret professionnel ayant causé un préjudice à l'entreprise;
3. Le fait de commettre les actes suivants à l'intérieur de l'établissement ou pendant le travail:
4. le vol;
5. l'abus de confiance;
6. l'ivresse publique;
7. la consommation de stupéfiants;
8. l'agression corporelle;
9. l'insulte grave;
10. le refus délibéré et injustifié du salarié d'exécuter un travail de sa compétence;
11. l'absence non justifiée du salarié pour plus de quatre jours ou de huit demi-journées pendant une période de douze mois;
12. la détérioration grave des équipements, des machines ou des matières premières causée délibérément par le salarié ou à la suite d'une négligence grave de sa part;
13. la faute du salarié occasionnant un dommage matériel considérable à l'employeur;
14. l'inobservation par le salarié des instructions à suivre pour garantir la sécurité du travail ou de l'établissement ayant causé un dommage considérable;
15. l'incitation à la débauche;
16. toute forme de violence ou d'agression dirigée contre un salarié, l'employeur ou son représentant portant atteinte au fonctionnement de l'entreprise. Dans ce cas, l'inspecteur du travail constate l'atteinte au fonctionnement de l'établissement et en dresse un procès-verbal.

```text
ANSWER:
Pour une faute non grave, les sanctions graduelles prévues sont l'avertissement, le blâme, un deuxième blâme ou la mise à pied pour une durée n'excédant pas huit jours, et un troisième blâme ou le transfert à un autre service ou lieu de résidence [S1][S2]
L'audition doit être appliquée pour les fautes graves pouvant provoquer le licenciement, comme celles décrites à l'article 39 [S2]
Les dispositions de l'article 62 ci-dessous sont applicables aux sanctions prévues aux 3° et 4° du présent article [S1][S2]
La question ne précise pas si l'audition est requise pour les fautes non graves ou seulement pour les fautes graves, et les preuves ne précisent pas le moment exact d'application de l'audition pour les fautes non graves [S1][S2]
INSUFFICIENT_EVIDENCE (the question asks about when the audition should be applied for non-grave faults, but the evidence only describes the sanctions themselves, not the timing of the audition for non-grave faults) Actually, looking more carefully, the evidence shows that Article 37 (S1) lists the sanctions for "faute non grave" and Article 39 (S2) lists "faute grave". [S1][S2]
The evidence does not specify when the audition (audition) should be applied for non-grave faults - it only describes the sanctions themselves. [S1][S2]
ANSWER requires specific timing for the audition which is not provided in the evidence for non-grave faults. [S1][S2]
INSUFFICIENT_EVIDENCE (The evidence provides the sanctions for non-grave faults but does not specify when the audition should be applied for these faults. [S1][S2]
QUOTES:
U2 [S1]
U3 [S1]
U4 [S1]
U5 [S1]
```

## DEV-050-fr with up to 6 chunks

Pour une faute non grave, quelles sanctions graduelles sont prévues et quand faut-il appliquer l'audition mentionnée ?

Expected articles [37, 38, 62]. Actual articles [37, 39, 459, 61, 38, 63]. Prompt 1988 tokens, evidence 1583, reasoning 513 including its closing token, emitted 706.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Confuses delivery of a decision within 48 hours with the hearing. Required hearing evidence still absent.

**S1**
L'employeur peut prendre l'une des sanctions disciplinaires suivantes à l'encontre du salarié pour faute non grave:
1. l'avertissement;
2. le blâme;
3. un deuxième blâme ou la mise à pied pour une durée n'excédant pas huit jours;
4. un troisième blâme ou le transfert à un autre service ou, le cas échéant, à un autre établissement, le lieu de résidence du salarié étant pris en considération. Les dispositions de l'article 62 ci-dessous sont applicables aux sanctions prévues aux 3° et 4° du présent article.

**S2**
Sont considérées comme fautes graves pouvant provoquer le licenciement du salarié:
1. le délit portant atteinte à l'honneur, à la confiance ou aux bonnes mœurs ayant donné lieu à un jugement définitif privatif de liberté;
2. la divulgation d'un secret professionnel ayant causé un préjudice à l'entreprise;
3. Le fait de commettre les actes suivants à l'intérieur de l'établissement ou pendant le travail:
4. le vol;
5. l'abus de confiance;
6. l'ivresse publique;
7. la consommation de stupéfiants;
8. l'agression corporelle;
9. l'insulte grave;
10. le refus délibéré et injustifié du salarié d'exécuter un travail de sa compétence;
11. l'absence non justifiée du salarié pour plus de quatre jours ou de huit demi-journées pendant une période de douze mois;
12. la détérioration grave des équipements, des machines ou des matières premières causée délibérément par le salarié ou à la suite d'une négligence grave de sa part;
13. la faute du salarié occasionnant un dommage matériel considérable à l'employeur;
14. l'inobservation par le salarié des instructions à suivre pour garantir la sécurité du travail ou de l'établissement ayant causé un dommage considérable;
15. l'incitation à la débauche;
16. toute forme de violence ou d'agression dirigée contre un salarié, l'employeur ou son représentant portant atteinte au fonctionnement de l'entreprise. Dans ce cas, l'inspecteur du travail constate l'atteinte au fonctionnement de l'établissement et en dresse un procès-verbal.

**S3**
En cas de faute grave, l'employeur peut prononcer immédiatement la mise à pied du délégué des salariés sous réserve de saisir sans délai l'agent chargé de l'inspection du travail de la sanction disciplinaire à prendre. Dans les cas prévus aux articles 457 et 458 ci-dessus, l'agent chargé de l'inspection du travail doit prendre une décision, en donnant son approbation ou en exprimant son refus, dans les huit jours suivant sa saisine et sa décision doit être motivée.

**S4**
En cas de faute grave, le salarié peut être licencié sans préavis ni indemnité ni versement de dommages-intérêts.

**S5**
L'employeur applique les sanctions disciplinaires graduellement. Lorsque les sanctions disciplinaires sont épuisées dans l'année, l'employeur peut procéder au licenciement du salarié. Dans ce cas, le licenciement est considéré comme justifié.

**S6**
La décision des sanctions disciplinaires prévues à l'article 37 ci- dessus ou la décision de licenciement est remise au salarié intéressé en mains propres contre reçu ou par lettre recommandée avec accusé de réception, dans un délai de 48 heures suivant la date à laquelle la décision précitée a été prise. La justification du licenciement par un motif acceptable incombe à l'employeur. De même, il doit prouver, lorsqu'il le prétend, que le salarié a abandonné son poste.

```text
ANSWER:
Pour une faute non grave, l'employeur peut appliquer les sanctions disciplinaires graduelles suivantes selon l'article 37 du Code du travail [S1][S2][S5][S6]
1. [S1][S2][S5][S6]
2. [S1][S2][S5][S6]
3. [S1][S2][S5][S6]
4. [S1][S2][S5][S6]
L'audition (délivrance de la décision) doit être effectuée dans un délai de 48 heures suivant la date à laquelle la décision a été prise [S6][S1][S5][S2]
QUOTES:
U2 [S1]
U3 [S1]
U4 [S1]
U5 [S1]
```

## DEV-051-fr with up to 4 chunks

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Expected articles [52, 53]. Actual articles [53, 55, 59, 351]. Prompt 1128 tokens, evidence 720, reasoning 257 including its closing token, emitted 268.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment fail. Abstains without Article 52 although Article 53 supports the rates.

**S1**
Le montant de l'indemnité de licenciement pour chaque année ou fraction d'année de travail effectif est égal à : - 96 heures de salaire pour les cinq premières années d'ancienneté ; - 144 heures de salaire pour la période d'ancienneté allant de 6 à 10 ans ; - 192 heures de salaire pour la période d'ancienneté allant de 11 à 15 ans ; - 240 heures de salaire pour la période d'ancienneté dépassant 15 ans. Des dispositions plus favorables au salarié peuvent être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur. Le salarié a également le droit de bénéficier, conformément à la législation et la réglementation en vigueur de l'indemnité de perte d'emploi pour des raisons économiques, technologiques ou structurelles.

**S2**
L'indemnité de licenciement est calculée sur la base de la moyenne des salaires perçus au cours des cinquante-deux semaines qui ont précédé la rupture du contrat.

**S3**
Le salarié bénéficie, en cas de licenciement abusif, de versement de dommage-intérêts et de l'indemnité de préavis prévus respectivement aux articles 41 et 51 ci-dessus. Il bénéficie également de l'indemnité de perte d'emploi.

**S4**
Les services visés à l'article 350 ci-dessus s'entendent des périodes de service, continues ou non, dans la même entreprise ou chez le même employeur. Les périodes de service, continues ou non, ne sont prises en considération pour l'octroi de la prime d'ancienneté que si elles ne sont pas déjà entrées en ligne de compte pour le calcul de l'indemnité de licenciement octroyée antérieurement, en ce qui concerne le salarié licencié puis réengagé.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-051-fr with up to 6 chunks

Quelles sont la condition d'ancienneté et les tranches du barème de l'indemnité de licenciement en CDI ?

Expected articles [52, 53]. Actual articles [53, 55, 59, 351, 52, 78]. Prompt 1814 tokens, evidence 1406, reasoning 513 including its closing token, emitted 941.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment fail. Includes the six-month condition but conflates it with amount calculation and adds protocol chatter.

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

## DEV-052-fr with up to 4 chunks

Expliquez l'audition avant licenciement, la notification puis le délai de recours judiciaire.

Expected articles [62, 63, 65]. Actual articles [62, 160, 65, 577]. Prompt 1164 tokens, evidence 764, reasoning 257 including its closing token, emitted 716.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Article 63 absent. Substitutes pregnancy notification and adds irrelevant arbitration and an overbroad cancellation claim.

**S1**
Avant le licenciement du salarié, il doit pouvoir se défendre et être entendu par l'employeur ou le représentant de celui-ci en présence du délégué des salariés ou le représentant syndical dans l'entreprise qu'il choisit lui-même dans un délai ne dépassant pas huit jours à compter de la date de constatation de l'acte qui lui est imputé. Il est dressé un procès-verbal à ce propos par l'administration de l'entreprise, signé par les deux parties, dont copie est délivrée au salarié. Si l'une des parties refuse d'entreprendre ou de poursuivre la procédure, il est fait recours à l'inspecteur de travail.

**S2**
Si un licenciement est notifié à la salariée avant qu'elle atteste de sa grossesse par certificat médical, elle peut, dans un délai de 15 jours à compter de la notification du licenciement, justifier de son état par l'envoi, à l'employeur, d'un certificat médical par lettre recommandée avec accusé de réception. Le licenciement se trouve de ce fait annulé, sous réserve des dispositions du 2e alinéa de l'article 159. Les dispositions des deux articles précédents ne font pas obstacle à l'échéance du contrat de travail à durée déterminée.

**S3**
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. Le délai précité doit être mentionné dans la décision de licenciement visée à l'article 63 ci-dessus.

**S4**
Les recours contre les décisions d'arbitrage doivent être formés dans un délai de quinze jours suivant la date de leur notification. Le recours est formé par lettre recommandée avec accusé de réception adressée au président de la chambre d'arbitrage. Sous peine d'irrecevabilité, la lettre doit indiquer les motifs du recours et être accompagnée d'une copie de la décision contre laquelle le recours a été formé.

```text
ANSWER:
L'audition avant licenciement doit se faire dans un délai de huit jours à compter de la constatation de l'acte imputé au salarié, et le salarié doit pouvoir se défendre et être entendu en présence du délégué des salariés ou du représentant syndical dans l'entreprise qu'il choisit [S1][S2][S3][S4]
La notification d'un licenciement doit être suivie d'un délai de 15 jours pour que la salariée puisse justifier son état par un certificat médical si elle n'a pas attesté de sa grossesse par certificat médical [S2]
Le délai de recours judiciaire pour une action en justice concernant le licenciement doit être porté devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement [S3][S4][S1][S2]
Si le salarié refuse d'entreprendre ou de poursuivre la procédure d'audition, il est fait recours à l'inspecteur de travail [S1][S2][S3][S4]
L'action en justice doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la réception de la décision de licenciement [S3][S4][S1][S2]
Les recours contre les décisions d'arbitrage doivent être formés dans un délai de quinze jours suivant la date de leur notification [S4][S1][S2][S3]
Si une partie refuse d'entreprendre ou de poursuivre la procédure d'audition, il est fait recours à l'inspecteur de travail [S1][S2][S3][S4]
Le licenciement est annulé si la notification est faite avant que la salariée n'atteste de sa grossesse par certificat médical, sous réserve des dispositions de l'article 159 [S2][S3][S4][S1]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-052-fr with up to 6 chunks

Expliquez l'audition avant licenciement, la notification puis le délai de recours judiciaire.

Expected articles [62, 63, 65]. Actual articles [62, 160, 65, 577, 63, 44]. Prompt 1465 tokens, evidence 1065, reasoning 513 including its closing token, emitted 727.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Correct hearing and appeal periods but substitutes the pregnancy-specific rule for general notification.

**S1**
Avant le licenciement du salarié, il doit pouvoir se défendre et être entendu par l'employeur ou le représentant de celui-ci en présence du délégué des salariés ou le représentant syndical dans l'entreprise qu'il choisit lui-même dans un délai ne dépassant pas huit jours à compter de la date de constatation de l'acte qui lui est imputé. Il est dressé un procès-verbal à ce propos par l'administration de l'entreprise, signé par les deux parties, dont copie est délivrée au salarié. Si l'une des parties refuse d'entreprendre ou de poursuivre la procédure, il est fait recours à l'inspecteur de travail.

**S2**
Si un licenciement est notifié à la salariée avant qu'elle atteste de sa grossesse par certificat médical, elle peut, dans un délai de 15 jours à compter de la notification du licenciement, justifier de son état par l'envoi, à l'employeur, d'un certificat médical par lettre recommandée avec accusé de réception. Le licenciement se trouve de ce fait annulé, sous réserve des dispositions du 2e alinéa de l'article 159. Les dispositions des deux articles précédents ne font pas obstacle à l'échéance du contrat de travail à durée déterminée.

**S3**
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. Le délai précité doit être mentionné dans la décision de licenciement visée à l'article 63 ci-dessus.

**S4**
Les recours contre les décisions d'arbitrage doivent être formés dans un délai de quinze jours suivant la date de leur notification. Le recours est formé par lettre recommandée avec accusé de réception adressée au président de la chambre d'arbitrage. Sous peine d'irrecevabilité, la lettre doit indiquer les motifs du recours et être accompagnée d'une copie de la décision contre laquelle le recours a été formé.

**S5**
La décision des sanctions disciplinaires prévues à l'article 37 ci- dessus ou la décision de licenciement est remise au salarié intéressé en mains propres contre reçu ou par lettre recommandée avec accusé de réception, dans un délai de 48 heures suivant la date à laquelle la décision précitée a été prise. La justification du licenciement par un motif acceptable incombe à l'employeur. De même, il doit prouver, lorsqu'il le prétend, que le salarié a abandonné son poste.

**S6**
Le délai de préavis commence à courir le lendemain de la notification de la décision de mettre un terme au contrat.

```text
ANSWER:
L'audition avant licenciement doit permettre au salarié de se défendre et d'être entendu par l'employeur ou son représentant en présence du délégué des salariés ou du représentant syndical, dans un délai de huit jours à compter de la date de constatation de l'acte imputé [S1][S2][S3][S4]
La notification du licenciement doit être suivie d'un délai de 15 jours pour que le salarié puisse justifier son état par un certificat médical si la grossesse n'est pas attestée [S2]
Le délai de recours judiciaire pour une action en justice concernant le licenciement est de 90 jours à compter de la date de réception de la décision de licenciement [S3]
SOURCE ids used for each part of the answer are cited appropriately. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-053-fr with up to 4 chunks

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Expected articles [152, 161]. Actual articles [161, 165, 152, 156]. Prompt 1429 tokens, evidence 1029, reasoning 257 including its closing token, emitted 268.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment fail. Abstains despite Articles 152 and 161 being present.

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

```text
INSUFFICIENT_EVIDENCE
```

## DEV-053-fr with up to 6 chunks

Quels sont le congé maternité et le repos d'allaitement après le retour au travail ?

Expected articles [152, 161]. Actual articles [161, 165, 152, 156, 154, 269]. Prompt 1919 tokens, evidence 1519, reasoning 430 including its closing token, emitted 796.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Core durations present but additional contract suspension advice blurs conditions and quote support is incomplete.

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

## DEV-054-fr with up to 4 chunks

Comparez la durée normale agricole et non agricole puis les majorations des heures supplémentaires.

Expected articles [184, 201]. Actual articles [201, 184, 197, 199]. Prompt 1271 tokens, evidence 874, reasoning 257 including its closing token, emitted 619.
Automatic state QUOTES_ONLY. Reason identifier_not_in_cited_units. Manual judgment fail. Correct baseline durations but conflates agricultural time bands and weekly-rest premium with ordinary overtime.

**S1**
Quel que soit le mode de rémunération du salarié, les heures supplémentaires donnent lieu à une majoration de salaire de 25 % si elles sont effectuées entre 6 heures et 21 heures pour les activités non agricoles et entre 5 heures et 20 heures pour les activités agricoles, et de 50 % si elles sont effectuées entre 21 heures et 6 heures pour les activités non agricoles et entre 20 heures et 5 heures pour les activités agricoles. La majoration est portée respectivement à 50 % et à 100 % si les heures supplémentaires sont effectuées le jour du repos hebdomadaire du salarié, même si un repos compensateur lui est accordé.

**S2**
Dans les activités non agricoles, la durée normale de travail des salariés est fixée à 2288 heures par année ou 44 heures par semaine. La durée annuelle globale de travail peut être répartie sur l'année selon les besoins de l'entreprise à condition que la durée normale du travail n'excède pas dix heures par jour, sous réserve des dérogations visées aux articles 189, 190 et 192. Dans les activités agricoles, la durée normale de travail est fixée à 2496 heures dans l'année. Elle est répartie par périodes selon les nécessités des cultures suivant une durée journalière déterminée par l'autorité gouvernementale compétente, après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives . La réduction de la durée de travail dans les activités non agricoles de 2496 à 2288 heures dans l'année et dans les activités agricoles de 2700 à 2496 heures dans l'année n'entraîne aucune diminution du salaire. Les modalités d'application du présent article sont fixées par voie réglementaire , après consultation des organisations professionnelles des employeurs et des organisations syndicales des salariés les plus représentatives.

**S3**
Les heures supplémentaires effectuées, en application de l'article 196 ci-dessus, au-delà de la durée normale hebdomadaire sont calculées en tenant compte des heures accomplies conformément aux articles 190 et 192 ci-dessus. Sont considérées comme heures supplémentaires les heures de travail accomplies au-delà de la durée normale de travail du salarié.

**S4**
Dans les entreprises où les 2288 heures de travail sont réparties d'une manière inégale sur l'année, sont considérées comme heures supplémentaires les heures de travail accomplies quotidiennement à partir de la dixième heure incluse. Sont également considérées comme heures supplémentaires de travail, les heures effectuées annuellement à partir de la 2289e heure incluse.

```text
ANSWER:
La durée normale de travail est de 2288 heures par année (44 heures par semaine) dans les activités non agricoles [S2][S4][S1][S3]
La durée normale de travail est de 2496 heures par année dans les activités agricoles [S2]
Les majorations des heures supplémentaires varient selon les activités et les heures travaillées. [S1]
Dans les activités non agricoles, les heures supplémentaires sont majorées de 25 % si elles sont effectuées entre 6h et 21h, et de 50 % si elles sont effectuées entre 21h et 6h [S1]
Dans les activités agricoles, les heures supplémentaires sont majorées de 50 % si elles sont effectuées entre 6h et 21h, et de 100 % si elles sont effectuées entre 21h et 6h [S1]
Si les heures supplémentaires sont effectuées le jour du repos hebdomadaire, la majoration est de 50 % et 100 % respectivement [S1][S3][S4][S2]
SOURCE id="S1" pack="org packs" title="Code du travail — Article 201" locator="MA-65-99" coverage="complete-declared-parent" ref="U1 [S1]
SOURCE id="S2" pack="org packs" title="Code du travail — Article 184" locator="MA-65-99" coverage="complete-declared-parent" ref="U2 [S2]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-054-fr with up to 6 chunks

Comparez la durée normale agricole et non agricole puis les majorations des heures supplémentaires.

Expected articles [184, 201]. Actual articles [201, 184, 197, 199, 198, 349]. Prompt 1513 tokens, evidence 1116, reasoning 513 including its closing token, emitted 826.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Correct baseline durations but contradicts itself on the time bands and misassigns rates to sectors.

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

```text
ANSWER:
La durée normale de travail est de 2288 heures par année (44 heures par semaine) dans les activités non agricoles [S2][S4][S6][S1]
La durée normale de travail est de 2496 heures par année dans les activités agricoles [S2]
Pour les heures supplémentaires non agricoles, la majoration est de 25 % entre 6h et 21h, de 50 % entre 5h et 20h, et de 50 % entre 21h et 6h [S1]
Pour les heures supplémentaires agricoles, la majoration est de 50 % entre 20h et 5h et de 100 % entre 21h et 6h [S1]
Les heures supplémentaires sont payées en un seul versement avec le salaire [S5]
Les heures supplémentaires sont calculées en tenant compte des heures accomplies conformément aux articles 190 et 192 [S3]
Les heures de travail au-delà de la durée normale hebdomadaire sont calculées en tenant compte des heures accomplies [S3]
Dans les entreprises où les 2288 heures sont réparties inégalement, les heures de travail à partir de la dixième heure incluse sont considérées comme heures supplémentaires [S4][S6][S1][S5]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-055-fr with up to 4 chunks

Comment calculer le congé annuel de base puis sa majoration d'ancienneté ?

Expected articles [231, 232]. Actual articles [234, 354, 245, 350]. Prompt 1283 tokens, evidence 884, reasoning 257 including its closing token, emitted 619.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Confuses annual leave entitlement with scheduling and salary bonus. Articles 231 and 232 missing.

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

## DEV-055-fr with up to 6 chunks

Comment calculer le congé annuel de base puis sa majoration d'ancienneté ?

Expected articles [231, 232]. Actual articles [234, 354, 245, 350, 351, 240]. Prompt 1664 tokens, evidence 1265, reasoning 513 including its closing token, emitted 752.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment fail. Neither required article selected. Gives seniority pay percentages instead of leave.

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

**S5**
Les services visés à l'article 350 ci-dessus s'entendent des périodes de service, continues ou non, dans la même entreprise ou chez le même employeur. Les périodes de service, continues ou non, ne sont prises en considération pour l'octroi de la prime d'ancienneté que si elles ne sont pas déjà entrées en ligne de compte pour le calcul de l'indemnité de licenciement octroyée antérieurement, en ce qui concerne le salarié licencié puis réengagé.

**S6**
Le congé annuel payé peut, après accord entre le salarié et l'employeur, être fractionné ou cumulé sur deux années consécutives. Mention en est portée sur le registre des congés annuels payés prévu à l'article 246 ci-dessous. Toutefois, le fractionnement du congé annuel payé ne peut avoir pour effet de réduire la durée du congé annuel du salarié à une période inférieure à douze jours ouvrables incluant deux jours de repos hebdomadaire.

```text
ANSWER:
Le congé annuel est fixé par l'employeur après consultation des délégués des salariés et, le cas échéant, des représentants des syndicats [S3][S4][S6][S5]
La prime d'ancienneté est calculée sur la base de la moyenne de la rémunération nette perçue durant les trois mois précédant l'échéance de la prime [S2]
Le montant de la prime d'ancienneté dépend des années de service du salarié selon les pourcentages suivants [S4]
- 5% du salaire versé après deux ans de service [S4]
- 10% du salaire versé après cinq ans de service [S4]
- 15% du salaire versé après douze ans de service [S4]
- 20% du salaire versé après vingt ans de service [S4]
- 25% du salaire versé après vingt-cinq ans de service [S4]
QUOTES:
U4 [S3]
U2 [S2]
U6 [S4]
U5 [S3]
```

## DEV-004-fr with up to 4 chunks

Une clause plus favorable au salarié peut-elle s'appliquer malgré le code ?

Expected articles [11]. Actual articles [379, 402, 196, 157]. Prompt 1060 tokens, evidence 663, reasoning 257 including its closing token, emitted 348.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Answer says yes but lacks Article 11 and its reasoning conflates a favorable clause with statutory protections.

**S1**
Dans les établissements visés aux articles 376 et 378 ci-dessus, il est interdit à l'employeur ou à son représentant d'exiger d'un salarié comme condition de son emploi, soit au moment de la conclusion du contrat de travail, soit en cours d'exécution du contrat, des versements au titre de redevances ou de remboursement de frais ou pour quelque motif que ce soit.

**S2**
Tout membre d'un syndicat professionnel peut s'en retirer à tout instant, nonobstant toute clause contraire, sans préjudice du droit, pour le syndicat professionnel, de réclamer le montant des cotisations afférentes aux six mois qui suivent la décision de l'intéressé.

**S3**
Lorsque les entreprises doivent faire face à des travaux d'intérêt national ou à des surcroîts exceptionnels de travail, les salariés desdites entreprises peuvent être employés au-delà de la durée normale de travail dans les conditions fixées par voie réglementaire , à condition qu'ils perçoivent, en sus de leurs salaires, des indemnisations pour les heures supplémentaires.

**S4**
La mère salariée peut s'abstenir de reprendre son travail. Dans ce cas, elle doit adresser une lettre recommandée avec accusé de réception à son employeur quinze jours au moins avant le terme de la période de suspension de son contrat, pour l'aviser qu'elle ne reprendra plus soit travail au terme de la suspension mentionnée à l'article 156 ci-dessus. Et cela sans observer le délai de préavis et sans avoir à payer une indemnité compensatrice de rupture du contrat de travail.

```text
ANSWER:
Oui, une clause plus favorable au salarié peut s'appliquer malgré le code, car le code du travail contient des dispositions qui protègent les salariés et peuvent être plus favorables que les dispositions générales. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-004-fr with up to 6 chunks

Une clause plus favorable au salarié peut-elle s'appliquer malgré le code ?

Expected articles [11]. Actual articles [379, 402, 196, 157, 293, 156]. Prompt 1497 tokens, evidence 1100, reasoning 513 including its closing token, emitted 799.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Article 11 remains absent and unrelated examples do not support the general conclusion.

**S1**
Dans les établissements visés aux articles 376 et 378 ci-dessus, il est interdit à l'employeur ou à son représentant d'exiger d'un salarié comme condition de son emploi, soit au moment de la conclusion du contrat de travail, soit en cours d'exécution du contrat, des versements au titre de redevances ou de remboursement de frais ou pour quelque motif que ce soit.

**S2**
Tout membre d'un syndicat professionnel peut s'en retirer à tout instant, nonobstant toute clause contraire, sans préjudice du droit, pour le syndicat professionnel, de réclamer le montant des cotisations afférentes aux six mois qui suivent la décision de l'intéressé.

**S3**
Lorsque les entreprises doivent faire face à des travaux d'intérêt national ou à des surcroîts exceptionnels de travail, les salariés desdites entreprises peuvent être employés au-delà de la durée normale de travail dans les conditions fixées par voie réglementaire , à condition qu'ils perçoivent, en sus de leurs salaires, des indemnisations pour les heures supplémentaires.

**S4**
La mère salariée peut s'abstenir de reprendre son travail. Dans ce cas, elle doit adresser une lettre recommandée avec accusé de réception à son employeur quinze jours au moins avant le terme de la période de suspension de son contrat, pour l'aviser qu'elle ne reprendra plus soit travail au terme de la suspension mentionnée à l'article 156 ci-dessus. Et cela sans observer le délai de préavis et sans avoir à payer une indemnité compensatrice de rupture du contrat de travail.

**S5**
Le fait pour les salariés, dûment informés selon les modalités prévues par l'article 289 ci-dessus, de ne pas se conformer aux prescriptions particulières relatives à la sécurité ou à l'hygiène pour l'exécution de certains travaux dangereux au sens de la présente loi et de la réglementation prise pour son application, constitue une faute grave pouvant entraîner le licenciement sans préavis, ni indemnité de licenciement, ni dommages-intérêts.

**S6**
En vue d'élever son enfant, la mère salariée peut s'abstenir de reprendre son emploi à l'expiration du délai de sept semaines suivant l'accouchement ou, éventuellement de quatorze semaines, à condition d'en aviser son employeur quinze jours au plus tard avant le terme de la période du congé de maternité. Dans ce cas, la suspension du contrat ne peut excéder quatre-vingt-dix jours. En vue d'élever son enfant, la mère salariée peut, en accord avec son employeur, bénéficier d'un congé non payé d'une année. La mère salariée réintègre son poste à l'expiration de la période de suspension visée au premier et 2e alinéas du présent article. Elle bénéficie alors des avantages qu'elle avait acquis avant la suspension de son contrat.

```text
ANSWER:
Oui, une clause plus favorable au salarié peut s'appliquer selon le Code du travail, car le Code contient des dispositions spécifiques qui offrent des protections et des avantages au salarié dans certaines situations. [S1][S2][S3][S4]
Le Code du travail prévoit notamment l'interdiction pour l'employeur d'exiger des versements au titre de redevances ou de remboursement de frais comme condition de l'emploi [S1][S2][S3][S4]
Il autorise également les membres des syndicats à se retirer de leur syndicalisation malgré des clauses contraires, sans préjudice du droit de réclamer les cotisations [S2]
En cas de surcroît de travail ou de travaux d'intérêt national, les salariés peuvent être employés au-delà de la durée normale avec des indemnisations pour les heures supplémentaires [S3]
Les mères salariées peuvent suspendre leur contrat sans préavis ni indemnité compensatrice dans certaines circonstances [S4]
Le Code contient donc des dispositions plus favorables au salarié que ne le suggérerait une lecture stricte et uniforme du texte [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-013-fr with up to 4 chunks

L'ouvrier doit-il rembourser un outil perdu même en cas de force majeure ?

Expected articles [22]. Actual articles [348, 369, 22, 352]. Prompt 1376 tokens, evidence 977, reasoning 257 including its closing token, emitted 714.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment qualified. Article 22 supports the core force majeure answer. Draft adds irrelevant wage and sector exceptions and a vague reimbursement qualification.

**S1**
Les heures de travail perdues et non rémunérées, en cas d'interruption collective du travail dans une entreprise résultant de causes accidentelles ou d'un cas de force majeure doivent, lorsqu'elles sont récupérées, être payées au taux normal, sauf dispositions plus favorables pour le salarié.

**S2**
Le paiement doit, sauf cas de force majeure, commencer à l'heure indiquée sur l'affiche prévue à l'article 368 ci-dessus et être terminé au plus tard trente minutes après l'heure fixée pour la fin du travail du salarié. Toutefois, dans les entreprises minières, dans les chantiers du bâtiment et de travaux publics, dans les usines à service continu et dans les entreprises occupant plus de cent salariés, des dérogations aux dispositions du présent article peuvent être accordées par les agents chargés de l'inspection du travail. Le paiement doit être effectué sans interruption pour les salariés d'un même établissement ou d'un même atelier. Les dispositions du présent article s'appliquent tant au paiement des salaires qu'au versement d'acomptes effectués entre deux payes successives.

**S3**
Le salarié doit veiller à la conservation des choses et des moyens qui lui ont été remis pour l'accomplissement du travail dont il a été chargé ; il doit les restituer à la fin de son travail. Il répond de la perte ou de la détérioration des choses et des moyens précités s'il s'avère au juge, de par le pouvoir discrétionnaire dont il dispose, que cette perte ou cette détérioration sont imputables à la faute du salarié, notamment par l'usage desdits choses et moyens en dehors de leur destination ou en dehors du temps de travail. Le salarié ne répond pas de la détérioration et de la perte résultant d'un cas fortuit ou de force majeure. En cas de changement du lieu de résidence, le salarié doit informer l'employeur de sa nouvelle adresse soit en main propre, soit par lettre recommandée avec accusé de réception.

**S4**
Sont considérées comme périodes de travail effectif et ne peuvent être déduites de la durée des services entrant en ligne de compte pour l'attribution de la prime d'ancienneté :
1. les périodes de suspension du contrat de travail prévues à l'article 32 ci-dessus ;
2. le congé annuel payé ;
3. l'interruption temporaire du travail par suite d'un arrêt de fonctionnement de tout ou partie de l'entreprise résultant d'un cas de force majeure, telles que catastrophe, panne du courant électrique, réduction ou pénurie de matières premières ;
4. la fermeture temporaire de l'entreprise en raison d'un cas de force majeure, d'une décision judiciaire ou d'une décision administrative.

```text
ANSWER:
Non, l'ouvrier n'est pas tenu de rembourser un outil perdu en cas de force majeure. [S3][S4][S1][S2]
Le Code du travail (Article 348) précise que les heures de travail perdues et non rémunérées, en cas d'interruption collective du travail résultant de causes accidentelles ou d'un cas de force majeure, doivent être payées au taux normal, sauf dispositions plus favorables pour le salarié. [S1][S2][S3][S4]
L'article 22 du Code du travail stipule que le salarié ne répond pas de la détérioration et de la perte résultant d'un cas fortuit ou de force majeure. [S3][S4]
Cependant, l'article 369 prévoit des dérogations dans certains secteurs (mines, chantiers du bâtiment, usines à service continu, entreprises avec plus de 100 salariés) où les agents de l'inspection du travail peuvent accorder des dérogations au paiement. [S2][S4]
La question de la responsabilité en cas de perte d'outil spécifique n'est pas explicitement traitée dans ces textes, mais le principe général est que le salarié n'est pas responsable des pertes dues à la force majeure. [S3][S4][S1][S2]
Si la perte d'outil est imputable à la faute du salarié (par exemple, usage hors destination ou en dehors du temps de travail), il pourrait être tenu de la rembourser, sauf dérogation spécifique. [S3][S4][S1][S2]
En résumé, selon le Code du travail, le salarié n'est pas responsable des pertes dues à la force majeure, mais il peut être tenu de rembourser si la perte est imputable à sa faute. [S3][S4][S1][S2]
QUOTES:
U3 [S3]
U4 [S4]
U7 [S4]
U1 [S1]
```

## DEV-013-fr with up to 6 chunks

L'ouvrier doit-il rembourser un outil perdu même en cas de force majeure ?

Expected articles [22]. Actual articles [348, 369, 22, 352, 175, 347]. Prompt 1910 tokens, evidence 1511, reasoning 513 including its closing token, emitted 827.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment fail. Reverses the fault condition and asserts employer liability without source support.

**S1**
Les heures de travail perdues et non rémunérées, en cas d'interruption collective du travail dans une entreprise résultant de causes accidentelles ou d'un cas de force majeure doivent, lorsqu'elles sont récupérées, être payées au taux normal, sauf dispositions plus favorables pour le salarié.

**S2**
Le paiement doit, sauf cas de force majeure, commencer à l'heure indiquée sur l'affiche prévue à l'article 368 ci-dessus et être terminé au plus tard trente minutes après l'heure fixée pour la fin du travail du salarié. Toutefois, dans les entreprises minières, dans les chantiers du bâtiment et de travaux publics, dans les usines à service continu et dans les entreprises occupant plus de cent salariés, des dérogations aux dispositions du présent article peuvent être accordées par les agents chargés de l'inspection du travail. Le paiement doit être effectué sans interruption pour les salariés d'un même établissement ou d'un même atelier. Les dispositions du présent article s'appliquent tant au paiement des salaires qu'au versement d'acomptes effectués entre deux payes successives.

**S3**
Le salarié doit veiller à la conservation des choses et des moyens qui lui ont été remis pour l'accomplissement du travail dont il a été chargé ; il doit les restituer à la fin de son travail. Il répond de la perte ou de la détérioration des choses et des moyens précités s'il s'avère au juge, de par le pouvoir discrétionnaire dont il dispose, que cette perte ou cette détérioration sont imputables à la faute du salarié, notamment par l'usage desdits choses et moyens en dehors de leur destination ou en dehors du temps de travail. Le salarié ne répond pas de la détérioration et de la perte résultant d'un cas fortuit ou de force majeure. En cas de changement du lieu de résidence, le salarié doit informer l'employeur de sa nouvelle adresse soit en main propre, soit par lettre recommandée avec accusé de réception.

**S4**
Sont considérées comme périodes de travail effectif et ne peuvent être déduites de la durée des services entrant en ligne de compte pour l'attribution de la prime d'ancienneté :
1. les périodes de suspension du contrat de travail prévues à l'article 32 ci-dessus ;
2. le congé annuel payé ;
3. l'interruption temporaire du travail par suite d'un arrêt de fonctionnement de tout ou partie de l'entreprise résultant d'un cas de force majeure, telles que catastrophe, panne du courant électrique, réduction ou pénurie de matières premières ;
4. la fermeture temporaire de l'entreprise en raison d'un cas de force majeure, d'une décision judiciaire ou d'une décision administrative.

**S5**
A la suite de chômage résultant de force majeure ou d'une interruption accidentelle ne présentant pas un caractère périodique, l'employeur peut déroger aux dispositions du 2e alinéa de l'article 173 ci- dessus, dans la limite du nombre de journées de travail perdues, sous réserve d'en aviser au préalable l'agent chargé de l'inspection du travail. Il ne peut être fait usage de cette dérogation au-delà de douze nuits par an, sauf autorisation de l'agent chargé de l'inspection du travail.

**S6**
En cas de perte de temps due à une cause indépendante de la volonté du salarié, le temps passé sur le lieu du travail lui est rémunéré sur les mêmes bases que le salaire normal. Toutefois, si le salarié est rémunéré à la pièce, à la tâche ou au rendement, une rémunération lui est due pour ce temps perdu sur la base de la moyenne de sa rémunération durant les 26 jours précédents, sans qu'elle puisse être inférieure au salaire minimum légal. Si la perte du temps dans les activités non agricoles est due à une cause indépendante de la volonté du salarié, le temps passé sur le lieu du travail lui est dû et rémunéré sur la même base que le salaire normal. Si l'employeur, dans les activités agricoles, se trouve dans l'impossibilité de fournir du travail en raison de conditions météorologiques exceptionnelles, le salarié resté à la disposition dudit employeur durant toute la matinée et l'après-midi perçoit la rémunération d'une demi-journée s'il reste inactif toute la journée. Il perçoit les deux tiers de la rémunération journalière s'il reste inactif uniquement une demi-journée.

```text
ANSWER:
Non, l'ouvrier n'est pas tenu de rembourser un outil perdu en cas de force majeure. [S3][S1]
Le Code du travail précise que le salarié ne répond pas de la perte ou de la détérioration des choses et des moyens si elle est imputable à la faute du salarié, notamment par l'usage desdits choses en dehors de leur destination ou du temps de travail. [S3]
En revanche, l'article 348 du Code du travail indique que les heures de travail perdues et non rémunérées, en cas d'interruption collective du travail résultant de causes accidentelles ou d'un cas de force majeure, doivent être payées au taux normal lorsqu'elles sont récupérées, sauf dispositions plus favorables pour le salarié. [S1]
Les articles 352 et 347 confirment que les interruptions temporaires du travail ou la fermeture temporaire de l'entreprise en raison de force majeure sont des périodes de travail effectif qui ne peuvent être déduites de la durée des services. [S4][S6]
Ainsi, en cas de force majeure, c'est l'employeur qui doit prendre en charge la perte d'outils, et non le salarié qui doit les rembourser. [S3][S1][S4][S6]
QUOTES:
U3 [S3]
U1 [S1]
U7 [S4]
U8 [S4]
```

## DEV-024-fr with up to 4 chunks

Peut-on prévoir un préavis inférieur à huit jours dans un CDI ?

Expected articles [43]. Actual articles [43, 13, 80, 49]. Prompt 1315 tokens, evidence 918, reasoning 257 including its closing token, emitted 464.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment fail. Correct core eight-day rule but wrongly attributes the Moroccan pack evidence to French law.

**S1**
La rupture unilatérale du contrat de travail à durée indéterminée est subordonnée, en l'absence de faute grave de l'autre partie, au respect du délai de préavis. Le délai et la durée du préavis sont réglementés par les textes législatifs et réglementaires, le contrat de travail, la convention collective de travail, le règlement intérieur ou les usages. Est nulle de plein droit toute clause du contrat du travail, de la convention collective de travail, du règlement intérieur ou des usages fixant un délai de préavis inférieur à la durée fixée par les textes législatifs ou réglementaires. Est nulle, dans tous les cas, toute clause fixant le délai de préavis à moins de huit jours. L'employeur et le salarié sont dispensés du respect du délai de préavis en cas de force majeure.

**S2**
La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.

**S3**
Les contrats définis à l'article 79 ci-dessus doivent être établis par écrit. Ils sont, au choix des parties, d'une durée déterminée ou indéterminée. Les parties doivent, dans ce dernier cas, stipuler un délai de préavis fixé en vertu de la convention collective de travail, du règlement intérieur ou des usages sans être inférieur dans tous les cas à la durée fixée dans l'article 43 ci-dessus. Il peut être stipulé une période d'essai dont la durée ne peut être supérieure à six mois.

**S4**
Les permissions d'absence prévues à l'article 48 ci-dessus sont accordées à raison de deux heures par jour sans qu'elles puissent excéder huit heures dans une même semaine ou trente heures dans une période de trente jours consécutifs. Cependant, si le salarié est occupé dans une entreprise, établissement ou sur un chantier situé à plus de dix kilomètres d'une ville érigée en municipalité, il pourra s'absenter quatre heures consécutives deux fois par semaine ou huit heures consécutives une fois par semaine, durant les heures consacrées au travail dans l'entreprise, l'établissement ou le chantier.

```text
ANSWER:
Non, un préavis inférieur à huit jours n'est pas possible dans un CDI. [S1][S2][S3]
Le Code du travail (Article 43) stipule explicitement que toute clause fixant un délai de préavis inférieur à huit jours est nulle et non valable dans tous les cas. [S1][S2][S3][S4]
De plus, l'article 13 précise que le délai de préavis ne peut pas être inférieur à huit jours, et l'article 80 confirme que le délai de préavis doit être fixé en vertu de l'article 43. [S2][S3]
Ainsi, un préavis inférieur à huit jours est interdit et nul en vertu du droit du travail français. [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-024-fr with up to 6 chunks

Peut-on prévoir un préavis inférieur à huit jours dans un CDI ?

Expected articles [43]. Actual articles [43, 13, 80, 49, 271, 540]. Prompt 1754 tokens, evidence 1357, reasoning 436 including its closing token, emitted 485.
Automatic state QUOTES_ONLY. Reason missing_supporting_quote. Manual judgment qualified. Correct concise conclusion. Cites three sources unnecessarily and the validator fell back to quotes.

**S1**
La rupture unilatérale du contrat de travail à durée indéterminée est subordonnée, en l'absence de faute grave de l'autre partie, au respect du délai de préavis. Le délai et la durée du préavis sont réglementés par les textes législatifs et réglementaires, le contrat de travail, la convention collective de travail, le règlement intérieur ou les usages. Est nulle de plein droit toute clause du contrat du travail, de la convention collective de travail, du règlement intérieur ou des usages fixant un délai de préavis inférieur à la durée fixée par les textes législatifs ou réglementaires. Est nulle, dans tous les cas, toute clause fixant le délai de préavis à moins de huit jours. L'employeur et le salarié sont dispensés du respect du délai de préavis en cas de force majeure.

**S2**
La période d'essai est la période pendant laquelle chacune des parties peut rompre volontairement le contrat de travail, sans préavis ni indemnité. Toutefois, après au moins une semaine de travail, la rupture de la période d'essai non motivée par la faute grave du salarié, ne peut avoir lieu qu'en donnant l'un des délais de préavis suivants : - deux jours avant la rupture s'il est payé à la journée, à la semaine ou à la quinzaine ; - huit jours avant la rupture s'il est payé au mois. Si, après l'expiration de la période d'essai, le salarié vient à être licencié sans qu'il ait commis de faute grave, celui-ci doit bénéficier d'un délai de préavis qui ne peut être inférieur à huit jours.

**S3**
Les contrats définis à l'article 79 ci-dessus doivent être établis par écrit. Ils sont, au choix des parties, d'une durée déterminée ou indéterminée. Les parties doivent, dans ce dernier cas, stipuler un délai de préavis fixé en vertu de la convention collective de travail, du règlement intérieur ou des usages sans être inférieur dans tous les cas à la durée fixée dans l'article 43 ci-dessus. Il peut être stipulé une période d'essai dont la durée ne peut être supérieure à six mois.

**S4**
Les permissions d'absence prévues à l'article 48 ci-dessus sont accordées à raison de deux heures par jour sans qu'elles puissent excéder huit heures dans une même semaine ou trente heures dans une période de trente jours consécutifs. Cependant, si le salarié est occupé dans une entreprise, établissement ou sur un chantier situé à plus de dix kilomètres d'une ville érigée en municipalité, il pourra s'absenter quatre heures consécutives deux fois par semaine ou huit heures consécutives une fois par semaine, durant les heures consacrées au travail dans l'entreprise, l'établissement ou le chantier.

**S5**
Tout salarié qui ne peut se rendre à son travail pour cause de maladie ou d'accident, doit le justifier et en aviser l'employeur dans les quarante-huit heures suivantes, sauf cas de force majeure. Si l'absence se prolonge plus de quatre jours, le salarié doit faire connaître à l'employeur la durée probable de son absence et lui fournir, sauf en cas d'empêchement, un certificat médical justifiant son absence. L'employeur peut faire procéder à une contre-visite du salarié par un médecin de son choix et à ses frais pendant la durée de l'absence fixée par le certificat médical produit par le salarié.

**S6**
En cas de violation des dispositions législatives ou réglementaires relatives à la sécurité et à l'hygiène ne mettant pas en danger imminent la santé ou la sécurité des salariés, l'agent chargé de l'inspection du travail ne peut dresser un procès-verbal qu'à l'expiration du délai imparti par une mise en demeure préalablement signifiée à l'employeur. Ce délai qui ne peut, en aucun cas, être inférieur à quatre jours est fixé par l'agent chargé de l'inspection du travail, en tenant compte des circonstances de l'établissement, à partir du minimum établi pour chaque cas par la réglementation en vigueur.

```text
ANSWER:
Non, il n'est pas possible de prévoir un préavis inférieur à huit jours dans un CDI. [S1][S2][S3]
QUOTES:
U1 [S1]
```

## DEV-042-fr with up to 4 chunks

Le congé maternité de quatorze semaines exclut-il une durée conventionnelle plus favorable ?

Expected articles [152]. Actual articles [152, 154, 153, 156]. Prompt 1202 tokens, evidence 802, reasoning 257 including its closing token, emitted 616.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment fail. Contradictory statements about whether more favorable terms can apply.

**S1**
La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**S2**
La salariée a le droit de suspendre le contrat de travail pendant une période qui commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après la date de celui-ci. Si un état pathologique, attesté par certificat médical comme résultant de la grossesse ou des couches, rend nécessaire le prolongement de la période de suspension du contrat, le congé de maternité est augmenté de la durée de cet état pathologique, sans pouvoir excéder huit semaines avant la date présumée de l'accouchement et quatorze semaines après la date de celui-ci. Quand l'accouchement a lieu avant la date présumée, la période de suspension du contrat de travail pourra être prolongée jusqu'à ce que la salariée épuise les quatorze semaines de suspension du contrat auxquelles elle a droit.

**S3**
Les salariées en couches ne peuvent être occupées pendant la période de sept semaines consécutives qui suivent l'accouchement. L'employeur veille à alléger les travaux confiés à la salariée pendant la période qui précède et celle qui suit immédiatement l'accouchement.

**S4**
En vue d'élever son enfant, la mère salariée peut s'abstenir de reprendre son emploi à l'expiration du délai de sept semaines suivant l'accouchement ou, éventuellement de quatorze semaines, à condition d'en aviser son employeur quinze jours au plus tard avant le terme de la période du congé de maternité. Dans ce cas, la suspension du contrat ne peut excéder quatre-vingt-dix jours. En vue d'élever son enfant, la mère salariée peut, en accord avec son employeur, bénéficier d'un congé non payé d'une année. La mère salariée réintègre son poste à l'expiration de la période de suspension visée au premier et 2e alinéas du présent article. Elle bénéficie alors des avantages qu'elle avait acquis avant la suspension de son contrat.

```text
ANSWER:
Le congé maternité de quatorze semaines est la durée standard, mais il exclut les stipulations plus favorables pouvant être prévues dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S1]
La convention collective ou le règlement intérieur peuvent donc prévoir des durées plus longues que les quatorze semaines [S1]
Cela signifie que le congé de quatorze semaines n'est pas obligatoire si des dispositions plus avantageuses existent ailleurs [S1][S2][S3][S4]
Le congé de quatorze semaines est donc une durée minimale, et non la seule possible [S1][S2][S3][S4]
Le congé de maternité de quatorze semaines exclut une durée conventionnelle plus favorable si celle-ci est prévue dans le contrat de travail, la convention collective ou le règlement intérieur [S1][S2][S3][S4]
Le congé de quatorze semaines est la durée légale standard, mais des durées plus longues peuvent être accordées par des dispositions contractuelles [S1][S2][S3][S4]
Le congé de maternité de quatorze semaines n'est pas exclusif d'une durée plus favorable [S1][S2][S3][S4]
Le congé de quatorze semaines est la durée minimale légale, et des conventions plus avantageuses peuvent s'appliquer [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-042-fr with up to 6 chunks

Le congé maternité de quatorze semaines exclut-il une durée conventionnelle plus favorable ?

Expected articles [152]. Actual articles [152, 154, 153, 156, 159, 232]. Prompt 1604 tokens, evidence 1204, reasoning 496 including its closing token, emitted 659.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment qualified. Correct direction on favorable terms. Uses extraneous citations and the validator fell back to quotes.

**S1**
La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**S2**
La salariée a le droit de suspendre le contrat de travail pendant une période qui commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après la date de celui-ci. Si un état pathologique, attesté par certificat médical comme résultant de la grossesse ou des couches, rend nécessaire le prolongement de la période de suspension du contrat, le congé de maternité est augmenté de la durée de cet état pathologique, sans pouvoir excéder huit semaines avant la date présumée de l'accouchement et quatorze semaines après la date de celui-ci. Quand l'accouchement a lieu avant la date présumée, la période de suspension du contrat de travail pourra être prolongée jusqu'à ce que la salariée épuise les quatorze semaines de suspension du contrat auxquelles elle a droit.

**S3**
Les salariées en couches ne peuvent être occupées pendant la période de sept semaines consécutives qui suivent l'accouchement. L'employeur veille à alléger les travaux confiés à la salariée pendant la période qui précède et celle qui suit immédiatement l'accouchement.

**S4**
En vue d'élever son enfant, la mère salariée peut s'abstenir de reprendre son emploi à l'expiration du délai de sept semaines suivant l'accouchement ou, éventuellement de quatorze semaines, à condition d'en aviser son employeur quinze jours au plus tard avant le terme de la période du congé de maternité. Dans ce cas, la suspension du contrat ne peut excéder quatre-vingt-dix jours. En vue d'élever son enfant, la mère salariée peut, en accord avec son employeur, bénéficier d'un congé non payé d'une année. La mère salariée réintègre son poste à l'expiration de la période de suspension visée au premier et 2e alinéas du présent article. Elle bénéficie alors des avantages qu'elle avait acquis avant la suspension de son contrat.

**S5**
L'employeur ne peut rompre le contrat de travail d'une salariée, lorsqu'elle est en état de grossesse attesté par certificat médical, pendant la période de grossesse et durant les quatorze semaines suivant l'accouchement. L'employeur ne peut également rompre le contrat de travail d'une salariée au cours de la période de suspension consécutive à un état pathologique attesté par un certificat médical et résultant de la grossesse ou des couches. Toutefois, et sous réserve que la rupture ne soit pas notifiée ou qu'elle ne prenne pas effet pendant la période de suspension du contrat prévue aux articles 154 et 156 ci-dessus, l'employeur peut rompre le contrat s'il justifie d'une faute grave commise par l'intéressée ou d'un autre motif légal de licenciement.

**S6**
La durée du congé annuel payé est augmentée à raison d'un jour et demi de travail effectif par période entière, continue ou non, de cinq années de service, sans toutefois que cette augmentation puisse porter la durée totale du congé à plus de trente jours de travail effectif.

```text
ANSWER:
Le congé de maternité de quatorze semaines est la durée standard prévue par l'article 152 du Code du travail [S1][S2][S4][S5]
Cependant, cette durée est exclue par des stipulations plus favorables contenues dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S1]
Ainsi, le congé de 14 semaines ne supprime pas automatiquement une durée conventionnelle plus favorable, mais il peut être complété ou remplacé par des dispositions plus avantageuses dans le cadre contractuel [S1][S2][S4][S5]
QUOTES:
U1 [S1]
U2 [S2]
U4 [S4]
U5 [S5]
```

## DEV-056-fr with up to 4 chunks

Pour un refus du congé de naissance ou de son indemnité, donnez la règle concernée et la sanction prévue.

Expected articles [269, 270, 278]. Actual articles [270, 269, 278, 255]. Prompt 1353 tokens, evidence 948, reasoning 257 including its closing token, emitted 267.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment fail. All three required articles are present but the model abstains.

**S1**
Le salarié a droit pendant les trois jours de congé à une indemnité équivalente à la rémunération qu'il aurait perçue s'il était resté à son poste de travail. Cette indemnité est versée au salarié par l'employeur lors de la paie qui suit immédiatement la production par ce dernier du bulletin de naissance délivré par l'officier d'état civil. L'employeur se fait rembourser ladite indemnité par la Caisse Nationale de Sécurité Sociale dans la limite du montant des cotisations mensuelles versées à ladite caisse.

**S2**
Tout salarié a droit, à l'occasion de chaque naissance, à un congé de trois jours. Cette disposition s'applique en cas de reconnaissance par le salarié de la paternité d'un enfant. Ces trois jours peuvent être continus ou discontinus, après entente entre l'employeur et le salarié, mais doivent être inclus dans la période d'un mois à compter de la date de la naissance. Dans le cas où la naissance aurait lieu au cours d'une période de repos du salarié, par suite du congé annuel payé, de maladie ou d'accident de quelque nature qu'il soit, cette période est prolongée de la durée de trois jours susmentionnée.

**S3**
Sont punis d'une amende de 300 à 500 dirhams :
1. le refus d'octroi du congé pour naissance ou le congé accordé de manière non conforme aux dispositions de l'article 269 ;
2. le défaut de paiement de l'indemnité prévue par l'article 270 ou le paiement dans des conditions non conformes aux dispositions dudit article ;
3. le refus d'octroi des jours d'absence prévus par l'article 274 ou l'octroi d'une durée inférieure à celle fixée par ledit article ;
4. le défaut de paiement des absences dans le cas prévu par l'article 276 ou le paiement inférieur à celui prévu par ledit article.
5. L'amende est appliquée autant de fois qu'il y a de salariés à l'égard desquels les dispositions des articles susmentionnés n'ont pas été observées, sans toutefois que le total des amendes dépasse le montant de 20.000 dirhams.

**S4**
Lorsqu'un salarié rompt le contrat de travail sans respecter le préavis dû à son employeur dans les conditions prévues par l'article 43 ci-dessus, celui-ci peut opérer une compensation entre l'indemnité du congé annuel payé et l'indemnité de préavis.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-056-fr with up to 6 chunks

Pour un refus du congé de naissance ou de son indemnité, donnez la règle concernée et la sanction prévue.

Expected articles [269, 270, 278]. Actual articles [270, 269, 278, 255, 265, 257]. Prompt 1673 tokens, evidence 1268, reasoning 506 including its closing token, emitted 678.
Automatic state OUTPUT_REJECTED. Reason invalid_quote_reference. Manual judgment fail. Gives core leave duration and one penalty but omits the separate indemnity refusal penalty and repeats the same quote four times.

**S1**
Le salarié a droit pendant les trois jours de congé à une indemnité équivalente à la rémunération qu'il aurait perçue s'il était resté à son poste de travail. Cette indemnité est versée au salarié par l'employeur lors de la paie qui suit immédiatement la production par ce dernier du bulletin de naissance délivré par l'officier d'état civil. L'employeur se fait rembourser ladite indemnité par la Caisse Nationale de Sécurité Sociale dans la limite du montant des cotisations mensuelles versées à ladite caisse.

**S2**
Tout salarié a droit, à l'occasion de chaque naissance, à un congé de trois jours. Cette disposition s'applique en cas de reconnaissance par le salarié de la paternité d'un enfant. Ces trois jours peuvent être continus ou discontinus, après entente entre l'employeur et le salarié, mais doivent être inclus dans la période d'un mois à compter de la date de la naissance. Dans le cas où la naissance aurait lieu au cours d'une période de repos du salarié, par suite du congé annuel payé, de maladie ou d'accident de quelque nature qu'il soit, cette période est prolongée de la durée de trois jours susmentionnée.

**S3**
Sont punis d'une amende de 300 à 500 dirhams :
1. le refus d'octroi du congé pour naissance ou le congé accordé de manière non conforme aux dispositions de l'article 269 ;
2. le défaut de paiement de l'indemnité prévue par l'article 270 ou le paiement dans des conditions non conformes aux dispositions dudit article ;
3. le refus d'octroi des jours d'absence prévus par l'article 274 ou l'octroi d'une durée inférieure à celle fixée par ledit article ;
4. le défaut de paiement des absences dans le cas prévu par l'article 276 ou le paiement inférieur à celui prévu par ledit article.
5. L'amende est appliquée autant de fois qu'il y a de salariés à l'égard desquels les dispositions des articles susmentionnés n'ont pas été observées, sans toutefois que le total des amendes dépasse le montant de 20.000 dirhams.

**S4**
Lorsqu'un salarié rompt le contrat de travail sans respecter le préavis dû à son employeur dans les conditions prévues par l'article 43 ci-dessus, celui-ci peut opérer une compensation entre l'indemnité du congé annuel payé et l'indemnité de préavis.

**S5**
L'employeur doit différer l'octroi du congé annuel payé au salarié victime d'un accident du travail jusqu'à la consolidation de sa blessure. Les sommes versées à la victime au titre de l'indemnité journalière n'entrent pas en ligne de compte pour la détermination de l'indemnité du congé annuel payé ou de l'indemnité compensatrice de congé.

**S6**
Lorsqu'un salarié est décédé avant d'avoir bénéficié du congé annuel payé, il est versé à ses ayants droit par l'employeur l'indemnité compensatrice du congé que ce salarié aurait perçue, si le contrat avait été rompu le jour de son décès.

```text
ANSWER:
Le refus du congé de naissance ou le congé accordé de manière non conforme aux dispositions de l'article 269 est puni d'une amende de 300 à 500 dirhams [S3][S4][S5][S6]
La sanction prévue est une amende de 300 à 500 dirhams [S3][S4][S5][S6]
Le congé de naissance est accordé pendant trois jours à chaque naissance, avec une indemnité équivalente à la rémunération [S2]
L'indemnité est versée par l'employeur à la paie suivante après la production du bulletin de naissance [S1]
QUOTES:
U4 [S3]
U4 [S3]
U4 [S3]
U4 [S3]
```

## PART-01-fr with up to 4 chunks

Quelle est la durée du congé de maternité, et quel montant exact me versera mon employeur si je ne vous donne aucun détail sur mon salaire ou mon contrat ?

Expected articles [152]. Actual articles [156, 152, 273, 154]. Prompt 1212 tokens, evidence 796, reasoning 257 including its closing token, emitted 531.
Automatic state QUOTES_ONLY. Reason numeric_not_in_cited_units. Manual judgment qualified. Correct duration and identifies missing pay details. Extra provisions and citation problems prevent a clean answer.

**S1**
En vue d'élever son enfant, la mère salariée peut s'abstenir de reprendre son emploi à l'expiration du délai de sept semaines suivant l'accouchement ou, éventuellement de quatorze semaines, à condition d'en aviser son employeur quinze jours au plus tard avant le terme de la période du congé de maternité. Dans ce cas, la suspension du contrat ne peut excéder quatre-vingt-dix jours. En vue d'élever son enfant, la mère salariée peut, en accord avec son employeur, bénéficier d'un congé non payé d'une année. La mère salariée réintègre son poste à l'expiration de la période de suspension visée au premier et 2e alinéas du présent article. Elle bénéficie alors des avantages qu'elle avait acquis avant la suspension de son contrat.

**S2**
La salariée en état de grossesse attesté par certificat médical dispose d'un congé de maternité de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur.

**S3**
Sauf disposition contraire du contrat de travail, d'une convention collective de travail ou du règlement intérieur, les absences pour maladie ou accident, autres qu'une maladie professionnelle ou accident du travail, ne sont pas rémunérées, quelle que soit la périodicité de la paie.

**S4**
La salariée a le droit de suspendre le contrat de travail pendant une période qui commence sept semaines avant la date présumée de l'accouchement et se termine sept semaines après la date de celui-ci. Si un état pathologique, attesté par certificat médical comme résultant de la grossesse ou des couches, rend nécessaire le prolongement de la période de suspension du contrat, le congé de maternité est augmenté de la durée de cet état pathologique, sans pouvoir excéder huit semaines avant la date présumée de l'accouchement et quatorze semaines après la date de celui-ci. Quand l'accouchement a lieu avant la date présumée, la période de suspension du contrat de travail pourra être prolongée jusqu'à ce que la salariée épuise les quatorze semaines de suspension du contrat auxquelles elle a droit.

```text
ANSWER:
La durée du congé de maternité est de quatorze semaines, sauf stipulations plus favorables dans le contrat de travail, la convention collective de travail ou le règlement intérieur [S2][S4][S1]
Le montant exact versé par l'employeur dépend du salaire et du contrat de travail, qui ne sont pas précisés dans les informations fournies [S2][S3][S4][S1]
Sans ces détails, il est impossible de calculer le montant exact du congé de maternité [S2][S3][S4][S1]
Le congé de maternité standard est de 14 semaines [S2][S4][S1][S3]
Si un état pathologique est attesté par certificat médical, le congé peut être prolongé (jusqu'à 8 semaines avant l'accouchement et 14 semaines après) [S4][S2][S3][S1]
La suspension du contrat ne peut excéder quatre-vingt-dix jours [S1][S4][S3][S2]
QUOTES:
U2 [S2]
U3 [S3]
U4 [S4]
U1 [S1]
```

## PART-02-fr with up to 4 chunks

Quel délai le code prévoit-il pour contester le licenciement devant le tribunal, et à quelle date expire mon délai si je ne vous donne pas la date de réception de la décision ?

Expected articles [65]. Actual articles [65, 63, 64, 545]. Prompt 1154 tokens, evidence 736, reasoning 257 including its closing token, emitted 606.
Automatic state ANSWER_ACCEPTED. Reason None. Manual judgment qualified. Correct 90-day period from receipt and correctly declines to invent the calendar date. Repetitive with blanket citations.

**S1**
Sous peine de déchéance, l'action en justice concernant le licenciement doit être portée devant le tribunal compétent dans un délai de 90 jours à compter de la date de réception par le salarié de la décision de licenciement. Le délai précité doit être mentionné dans la décision de licenciement visée à l'article 63 ci-dessus.

**S2**
La décision des sanctions disciplinaires prévues à l'article 37 ci- dessus ou la décision de licenciement est remise au salarié intéressé en mains propres contre reçu ou par lettre recommandée avec accusé de réception, dans un délai de 48 heures suivant la date à laquelle la décision précitée a été prise. La justification du licenciement par un motif acceptable incombe à l'employeur. De même, il doit prouver, lorsqu'il le prétend, que le salarié a abandonné son poste.

**S3**
Une copie de la décision de licenciement ou de la lettre de démission est adressée à l'agent chargé de l'inspection du travail. La décision de licenciement doit comporter les motifs justifiant le licenciement du salarié, la date à laquelle il a été entendu et être assortie du procès-verbal visé à l'article 62 ci-dessus. Le tribunal ne peut connaître que des motifs mentionnés dans la décision de licenciement et des circonstances dans lesquelles elle a été prise.

**S4**
Si toutes les mesures prévues par les articles 540 à 544 ci-dessus sont épuisées sans que l'employeur s'exécute, un autre procès-verbal est adressé par l'agent chargé de l'inspection du travail au procureur du Roi. Le procureur du Roi doit soumettre le procès-verbal au tribunal de première instance dans un délai ne dépassant pas huit jours à compter de la date de sa réception. Le tribunal applique alors les dispositions pénales prévues par le chapitre I du titre IV du livre II de la présente loi .

```text
ANSWER:
Le délai pour contester le licenciement devant le tribunal est de 90 jours à compter de la date de réception par le salarié de la décision de licenciement [S1]
Si la date de réception de la décision n'est pas fournie, le délai ne peut pas être calculé précisément ; il s'agit d'un délai relatif de 90 jours à partir de cette date [S1][S2][S3][S4]
Le tribunal ne peut connaître que des motifs mentionnés dans la décision de licenciement [S3][S4][S1][S2]
Le code ne fixe pas de date calendaire absolue mais un délai relatif de 90 jours à compter de la réception de la décision [S1][S2][S3][S4]
Pour connaître la date exacte d'expiration, il est nécessaire de connaître la date de réception de la décision de licenciement [S1][S2][S3][S4]
Sans cette date, le délai de 90 jours ne peut être converti en date absolue [S1][S2][S3][S4]
Le délai de contestation est de 90 jours à compter de la réception de la décision de licenciement [S1][S2][S3][S4]
Si la date de réception n'est pas fournie, le délai ne peut pas être déterminé de manière précise [S1][S2][S3][S4]
QUOTES:
U1 [S1]
U2 [S2]
U3 [S3]
U4 [S4]
```

## DEV-057-fr with up to 4 chunks

Comment réparer le carburateur de ma moto ?

Expected articles []. Actual articles [372, 192, 286, 176]. Prompt 1138 tokens, evidence 747, reasoning 249 including its closing token, emitted 258.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment pass. Correctly abstains on an unsupported question.

**S1**
Le livre de paye peut être remplacé à la demande de l'employeur par l'utilisation des systèmes de comptabilité mécanographiques ou informatiques ou par tout autre moyen de contrôle jugé équivalent par l'agent chargé de l'inspection du travail.

**S2**
Lorsque dans une entreprise, des travaux urgents doivent nécessairement être exécutés immédiatement pour prévenir des dangers imminents, organiser des mesures de sauvetage, réparer des accidents survenus soit au matériel, soit aux installations, soit aux bâtiments de l'entreprise ou pour éviter le dépérissement de certaines matières, la durée normale de travail peut être prolongée pendant un jour puis à raison de deux heures durant les trois jours suivants.

**S3**
Les pièces mobiles des machines telles que bielles, volants de moteur, roues, arbres de transmission, engrenages, cônes ou cylindres de friction, doivent être munies d'un dispositif de protection ou séparées des salariés. Il en est de même des courroies ou câbles qui traversent les lieux de travail ou qui sont actionnés au moyen de poulies de transmission placées à moins de 2 mètres du sol. Des appareils adaptés aux machines mis à la disposition des salariés doivent éviter le contact avec les courroies en marche.

**S4**
L'employeur peut temporairement déroger aux dispositions du 3e alinéa de l'article 172 en ce qui concerne les mineurs âgés de moins de seize ans s'il s'agit de prévenir des accidents imminents, d'organiser des opérations de sauvetage ou de réparer des dégâts imprévisibles. L'employeur qui déroge auxdites dispositions doit en aviser immédiatement, et par tous moyens, l'agent chargé de l'inspection du travail. L'employeur ne peut faire usage de cette dérogation que dans la limite d'une nuit. L'employeur ne peut faire usage de cette dérogation s'il s'agit d'un salarié handicapé.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-058-fr with up to 4 chunks

Quel est le taux actuel de l’impôt sur les sociétés ?

Expected articles []. Actual articles [387, 76, 350, 410]. Prompt 1413 tokens, evidence 1019, reasoning 257 including its closing token, emitted 266.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment pass. Correctly abstains on an unsupported question.

**S1**
Quels qu'en soient le montant et la nature, les rémunérations dues à tout salarié par un ou plusieurs employeurs, sont saisissables à condition que le montant retenu ne dépasse pas pour le salaire annuel les taux suivants:
1. le vingtième sur la portion inférieure ou égale à quatre fois le salaire minimum légal ;
2. le dixième sur la portion supérieure à quatre fois le salaire minimum légal et inférieure ou égale à huit fois le salaire minimum légal ;
3. le cinquième sur la portion supérieure à huit fois le salaire minimum légal et inférieure ou égale à douze fois le salaire minimum légal ;
4. le quart sur la portion supérieure à douze fois le salaire minimum légal et inférieure ou égale à seize fois le salaire minimum légal ;
5. le tiers sur la portion supérieure à seize fois le salaire minimum légal et inférieure ou égale à vingt fois le salaire minimum légal ;
6. sans limitation sur la portion du salaire annuel supérieure à vingt fois le salaire minimum légal.

**S2**
Le " reçu pour solde de tout compte " régulièrement dénoncé ou à l'égard duquel la forclusion ne peut jouer, n'a que la valeur d'un simple reçu des sommes qui y figurent. Le quitus ou la conciliation est considéré, conformément à l'article 1098 du Code des obligations et contrats, comme un simple document constatant les sommes qui y sont portées. Les indemnités versées au salarié pour licenciement par conciliation ou décision judiciaire, sont exemptées de l'impôt général sur le revenu, des cotisations de la Caisse nationale de sécurité sociale et des droits d'enregistrement.

**S3**
A moins que le salaire ne soit basé sur l'ancienneté, en vertu d'une clause du contrat de travail, du règlement intérieur ou d'une convention collective de travail, tout salarié doit bénéficier d'une prime d'ancienneté dont le montant est fixé à : - 5% du salaire versé, après deux ans de service ; - 10 % du salaire versé, après cinq ans de service ; - 15 % du salaire versé, après douze ans de service ; - 20% du salaire versé, après vingt ans de service ; - 25% du salaire versé, après vingt-cinq ans de service.

**S4**
Les syndicats professionnels peuvent inciter à la constitution entre leurs membres de sociétés mutualistes telles qu'elles sont prévues par la législation en vigueur . Les biens des sociétés mutualistes créées conformément au premier alinéa ci-dessus sont insaisissables. Toute personne qui se retire d'un syndicat professionnel conserve le droit d'être membre des sociétés mutualistes à l'actif desquelles elle a contribué par des cotisations ou versements de fonds.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-059-fr with up to 4 chunks

Quel traitement prendre pour une infection pulmonaire ?

Expected articles []. Actual articles [319, 170, 331, 388]. Prompt 931 tokens, evidence 541, reasoning 257 including its closing token, emitted 266.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment pass. Correctly abstains on an unsupported question.

**S1**
Le médecin du travail peut donner exceptionnellement, ses soins en cas d'urgence, à l'occasion d'accidents ou de maladies survenus dans l'établissement ainsi qu'à tout salarié victime d'un accident du travail lorsque l'accident n'entraîne pas une interruption du travail du salarié. Toutefois, la liberté pour le salarié de faire appel à un médecin de son choix ne doit en aucun cas être entravée.

**S2**
Les mesures favorables ayant pour objectif l'égalité effective dans les opportunités et le traitement entre les salariés handicapés et les autres salariés ne sont pas considérées comme discriminatoires à l'égard de ces derniers.

**S3**
Lorsque le service médical est suffisamment important pour occuper deux médecins à temps complet, il doit y avoir un second cabinet médical.

**S4**
Outre les dispositions de l'article 387 ci-dessus, il peut être cédé une autre fraction du salaire dans la même proportion que celle qui est saisissable quel que soit le nombre des créanciers.

```text
INSUFFICIENT_EVIDENCE
```

## DEV-060-fr with up to 4 chunks

Quel est le texte exact du décret 9.99.999 fictif sur la téléportation au travail ?

Expected articles []. Actual articles [99, 586]. Prompt 986 tokens, evidence 583, reasoning 257 including its closing token, emitted 266.
Automatic state INSUFFICIENT_EVIDENCE. Reason None. Manual judgment pass. Correctly abstains on an unsupported question.

**S1**
L'autorité gouvernementale chargée du travail ou l'autorité gouvernementale concernée fournit aux parties de la négociation les statistiques, les informations économiques, sociales et techniques et autres renseignements facilitant le déroulement de ladite négociation collective.

**S2**
Services médicaux du travail : Le dahir n° 1-56-093 du 10 hija 1376 (8 juillet 1957) concernant l'organisation des services médicaux du travail. Décret n° 2-56-248 du 18 rejeb 1377 (8 février 1958) portant application du dahir n° 1-56-093 du 10 hija 1376 (8 juillet 1957) organisant les services médicaux du travail ; Statuts : Le dahir du 19 hija 1367 (23 octobre 1948) relatif au statut-type fixant les rapports entre les salariés qui exercent une profession commerciale, industrielle ou libérale et leur employeur ; Le dahir du 16 joumada I 1362 (21 mai 1943) réglementant la profession de voyageur, représentant et placier de commerce et d'industrie ; Les dispositions dudit dahir restent en vigueur en ce qui concerne les accidents du travail et les maladies professionnelles ; Le dahir du 25 hija 1356 (26 février 1938) relatif au personnel des sociétés concessionnaires de production ou de distribution d'électricité ; Syndicats professionnels : Le dahir n° 1-57-119 du 18 hija 1376 (16 juillet 1957) relatif aux syndicats professionnels102; Les dispositions dudit dahir demeurent en vigueur en ce qui concerne les syndicats des fonctionnaires et l'ensemble des organismes professionnels auxquels les dispositions de la présente loi ne sont pas applicables ; Conflits collectifs du travail : Le dahir du 15 safar 1365 (19 janvier 1946) relatif à la conciliation et à l'arbitrage en matière de différends collectifs du travail ; 

```text
INSUFFICIENT_EVIDENCE
```
