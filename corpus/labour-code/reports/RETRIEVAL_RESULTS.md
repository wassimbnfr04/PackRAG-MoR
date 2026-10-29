# Full French-source layered retrieval development results

132 frozen developer queries ×8ablations =1,056actual retrieval/context records. **0generated answers.** Active evidence is the owner-collected French corpus. Multilingual queries test access to that evidence;the app/UI/answer language policy is unchanged.

This is developer source-relevance evaluation,not independent legal gold,legal currency,semantic answer accuracy or Android readiness. The owner worksheet remains empty. No layer is automatically promoted.

|Profile|Recall@1|Recall@4|Recall@8|All required@4|All required after budget|MRR|Required-label precision@4|Median retrieval ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|L0|43.1%|68.4%|73.7%|66.9%|55.6%|0.577|19.4%|273.2|
|L1|47.6%|66.1%|73.0%|64.5%|58.1%|0.598|18.5%|275.4|
|L2a|44.6%|64.8%|71.6%|62.9%|56.5%|0.585|18.3%|278.2|
|L2b|45.6%|69.1%|73.9%|67.7%|61.3%|0.603|20.0%|288.6|
|L3|46.8%|70.7%|75.5%|69.4%|61.3%|0.618|20.4%|295.3|
|L4rel|46.8%|70.0%|75.1%|66.9%|56.5%|0.606|20.4%|296.3|
|L4topic|46.8%|68.5%|77.8%|66.1%|58.1%|0.605|19.8%|291.1|
|L4combined|46.8%|69.2%|77.4%|67.7%|57.3%|0.599|20.4%|291.7|

## Languages over the same French evidence

|Profile|Query language|Supported queries|Recall@4|All required after budget|
|---|---|---:|---:|---:|
|L0|ar|58|53.2%|39.7%|
|L0|darija|8|50.0%|37.5%|
|L0|fr|58|86.2%|74.1%|
|L1|ar|58|48.3%|41.4%|
|L1|darija|8|37.5%|37.5%|
|L1|fr|58|87.9%|77.6%|
|L2a|ar|58|45.4%|36.2%|
|L2a|darija|8|37.5%|37.5%|
|L2a|fr|58|87.9%|79.3%|
|L2b|ar|58|50.6%|44.8%|
|L2b|darija|8|62.5%|50.0%|
|L2b|fr|58|88.5%|79.3%|
|L3|ar|58|52.3%|43.1%|
|L3|darija|8|62.5%|62.5%|
|L3|fr|58|90.2%|79.3%|
|L4rel|ar|58|50.9%|41.4%|
|L4rel|darija|8|62.5%|62.5%|
|L4rel|fr|58|90.2%|70.7%|
|L4topic|ar|58|54.0%|43.1%|
|L4topic|darija|8|62.5%|62.5%|
|L4topic|fr|58|83.9%|72.4%|
|L4combined|ar|58|55.2%|43.1%|
|L4combined|darija|8|62.5%|62.5%|
|L4combined|fr|58|84.2%|70.7%|

## What the layers mean

- L0:raw French article units;L1:add source-PDF breadcrumbs. Both keep the pinned document input format.
- L2a:add extractive summary/keyword FTS and summary vectors. L2b:add6static template-question vectors per unit. This is not a replication of LLM-authored HyPE.
- L3:add source-anchored lexicon terms to FTS only. Dense/user/generator question text stays unchanged.
- L4rel/topic/combined:bounded candidate-reference/topic promotions,max2new companions. All links remain unverified/nonmandatory;this is not calibrated dependency sufficiency.

Every dense/sparse channel deduplicates to canonical articles before fusion. Metrics never count duplicate question/sibling hits as additional relevant articles.

## Budget and unsupported questions

Context uses the existing official template and prepare()with complete sibling groups. A trial is retained only if every proposed unit fits the unchanged4chunk/1024prefill/1200evidence caps. Required-source demand is measured AFTERselection for scoring only;gold evidence is never supplied to selection or generation.

|Profile|Required set fits caps|Unsupported context proposal|Existing uncalibrated exact-alias permission on negatives|
|---|---:|---:|---:|
|L0|96.0%|100.0%|0.0%|
|L1|96.0%|100.0%|0.0%|
|L2a|96.0%|100.0%|0.0%|
|L2b|96.0%|100.0%|0.0%|
|L3|96.0%|100.0%|0.0%|
|L4rel|96.0%|100.0%|0.0%|
|L4topic|96.0%|100.0%|0.0%|
|L4combined|96.0%|100.0%|0.0%|

A nonempty experimental context is NOT an accepted answer. No sufficiency threshold was fitted. The old uncalibrated product gate and experimental permission must not be conflated.

## Audit and limits

Actual native requests:{'/apply-template': 12584, '/tokenize': 35611};logical requests:{'/apply-template': 56723, '/tokenize': 170122}. Exact-request caching reduces offline measurement repetition;budget timing cannot predict phone inference latency.
Paired-cluster bootstrap95%intervals,per-category tables and per-language metrics are in reports/retrieval-results.json. The intervals do not remove developer label bias,topic overlap or previous familiarity with the corpus.
Required-label precision may count useful but unlabeled related articles as irrelevant. Whole-article source grouping can prevent an otherwise relevant partial fragment being shown. Subject/rule annotations and candidate topic bundles remain unverified.
All actual questions,rankings,selected canonical source texts,token counts and decisions are in the run records. reports/retrieval-failures.csv separates top8misses from post-budget omissions and intrinsically oversized required sets.
No model switch,Android work,pin/default/budget change,new calibration or publication. Discuss any further semantic selection/default change with the owner before implementation.
