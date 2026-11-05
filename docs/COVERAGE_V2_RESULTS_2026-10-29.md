# Context-preserving coverage revision — 29 October 2026

**Outcome: failed context gate; do not promote coverage-v2.** The approved repair
improves several repair selections but worsens compound French law coverage. No
native answer was generated and no generator hallucination/semantic acceptance
judgment was made. Further policy changes and generation remain stopped pending
owner discussion. The earlier profiles and app defaults were preserved.

## Approved change and exact boundaries

After the owner asked for simpler clarification, they explicitly approved:
1. Retain the complete question alongside each focused span in embedding input.
2. Keep ordinary shared-object action conjunctions such as remove/replace together.
3. Use a bounded two-group fallback when an explicit separate-topic cue exists but
   the conservative matcher cannot form separate requests.

ADR-029 adds the separate opt-in `development-coverage-context-v2`. V1 remains
callable with its original span/scoring behavior. No raw source, pack embedding,
model, template, sampling setting, token budget or Android code was changed.
No new model/reranker/download or semantic search per part was introduced.

For split requests the exact encoder input is
`normalize(original_question + '\n' + focus_span)`, using the existing normalizer
on the whole concatenation. It contains question text
only, with no generated rewrite, inferred subject, expected answer or evidence.
The extra encoder call limit stays2. Unsplittable explicit compound requests use
at most2different declared groups in the actual whole-query fused order; ordinary
single requests keep one root. Existing calibrated/UNCALI permissions and mandatory
dependency/budget handling remain unchanged. These are uncalibrated heuristics,
not answerability or semantic-completeness guarantees.

## Validation and experiment

All48initial relevant contracts passed. After adding the v2 adjacent-runtime
single-call test, the full final suite passed1573tests,0failures/errors in46.86s.
Synthetic emissions in those tests establish interfaces, not model quality.

The native-tokenizer measurement used:
-39earlier French/repair questions as seen regression data.
-8new questions frozen before their first retrieval measurement:4French,4repair;
  6supported and2negative. Labels are assistant-authored development judgments,
  not independent or held-out gold. No revision was tuned after seeing these results.
-3profiles: original focused0.025, coverage-v1, coverage-v2.
-141actual PackRAG context runs, with real Granite/FTS/dense/RRF, verified pack
  snapshots, dependency handling, native LFM2.5 tokenizer and official template.

Every context reached `RETRIEVAL_ONLY_CONTEXT_READY`; that state means the prompt
was captured at the generation boundary, not that an answer was accepted. Native
completion requests were explicitly forbidden. Recorded calls after startup:
543apply-template and1629tokenize, **zero native completions**. All141prompts fit
the unchanged1024prefill/3072context budget. Generated2048/reasoning1024limits
were unchanged but were not exercised because generation was disabled.

All78earlier focused/v1contexts on the39seen cases reproduced their source order,
canonical hashes, generator text, runtime state and token budgets exactly.
This is a measured context/budget compatibility check, not an assertion about
unrecorded old token sequences or future model outputs.

## Recall@4 and other metrics

Metrics use unique labeled required source identities. Standard Precision@4 has
denominator4; precision over returned available results is separate. Complete
coverage requires ALL labeled sources, unlike MRR or a single relevant hit.
The repair corpus has only two whole-guide chunks; French has nine whole articles.
These are not large-corpus or general legal/repair accuracy measurements.

| Supported cohort | Questions | Raw Recall@4 | Raw Precision@4 | Available precision | MRR | nDCG@4 |
|---|---:|---:|---:|---:|---:|---:|
| French, seen + new |19|100%|32.89%|32.89%|1.000|1.000|
| Repair, seen + new |16|100%|32.81%|65.63%|1.000|1.000|

The raw retrieval rankings are shared by all three policies. The policy changes
occur afterward, so perfect raw Recall@4 does not imply complete selected context.

### Complete evidence AFTER actual token budgeting

| Cohort | Original focus | Coverage-v1 | Coverage-v2 |
|---|---:|---:|---:|
| Seen French supported |13/16|15/16|12/16|
| New French supported |2/3|2/3|2/3|
| All French supported |15/19|17/19|14/19|
| Seen repair supported |12/13|12/13|13/13|
| New repair supported |1/3|2/3|2/3|
| All repair supported |13/16|14/16|15/16|

The identical new-French2/3counts hide different failures: focus/v1miss SFR02;
v2retains SFR02but loses SFR01. The new-repair2/3counts also hide a swap: v1misses
SR02; v2fixes SR02but loses SR03. Do not interpret these aggregates as clean wins.

V2omits required evidence in FX01,FX02,FX03,FX04,SFR01,SR03. All six losses exist
before token budgeting; none is caused by overflow. The four earlier compound
French questions fall from coverage-v1's3/4to v2's0/4. Earlier compound repair
improves from2/3to3/3, but the new repair question SR03exposes another omission.

Mean selected contextual precision on supported French cases rises from94.74%
in v1to97.37%in v2 while complete coverage falls. Repair rises96.88%to100%.
Higher precision from keeping fewer passages is insufficient when required
passages are absent. Contextual precision uses the fixture's topical labels and
is not automatically the same as answer-bearing precision or source entailment.

All profiles still supply context on all7French and5repair negatives, including
topical missing-details questions and genuinely unrelated/wrong-device questions.
This records context admission; no wrong answer or successful abstention was
generated. Absolute relevance/applicability and final answer safety remain open.

## Manual context diagnosis

Actual selected source texts and request inputs were inspected; no answer string
matching or model judge was used. `manual-context-review.json` records reviewer
provenance and hashes of the exact raw case records. Full questions and all v2
selected source texts are in `QUESTIONS_AND_CONTEXTS_FOR_REVIEW.md`.

**Scope concatenation does not keep the requests distinct.** In each failed split,
both part inputs choose the same article/guide. For example:
- FX01asks annual work hours AND weekly rest. Both inputs choose184, losing205.
  The weekly-rest input scores184=0.92066versus205=0.88481.
- FX02asks maternity leave AND breastfeeding. Both choose161, losing152. Even
  the maternity-focused input scores161=0.93183versus152=0.87542.
- FX03asks probation duration/renewal AND notice. Both choose13, losing14.
- FX04and SFR01ask base annual leave AND seniority increment/cap. Both choose231,
  losing232. The previous unrelated143selection is removed, but coverage still fails.
- SR03asks preparation for fan cleaning AND cycle-tyre inspection. Both inputs
  choose the fan guide; the tyre-focused input scores fan0.87300versus tube0.85870.

These inputs and scores demonstrate insufficient differentiation between requests.
Saying the full question dominates the focus is an interpretation of that observed
behavior, not a measurement of internal model attention. For the four old French
compound cases, v1/v2extract the same spans and do not use the two-group fallback;
the scoped encoder input is the changed branch. No tokenizer overflow or absent
candidate is involved. Required sources remain present in the original top4.

**Action handling and bounded fallback helped particular repair cases.** RX02and
SR01remain one intact procedure request without extra embeddings. RX03,RX04and
SR02use two-group fallback and retain both actual guides. They fit the prompt
budget. This is encouraging for those cases only: a two-document corpus makes
two-group coverage easy, and no final guide/negative answer was evaluated.

Attribution: the observed failures are in question representation and root
allocation/selection. They are NOT newly observed LFM2.5 failures. Dataset size,
developer labels and absent independent review limit broader conclusions.

## Resources

Over47questions, v1uses75encoder calls; v2uses65, maximum3per question. V2has9split
requests,5explicit-two-group fallbacks and33whole-question requests. Fallback has
zero additional embeddings. Maximum prefill962in both coverage versions; v2median
651tokens versus v1median656across the47questions.

On this host, v2split coverage-stage median39.40ms, fallback1.03ms and whole-question
0.84ms. French split medians in this run are v1=20.83ms/v2=41.69ms. The concatenated
inputs are longer; these are descriptive single-run costs, not randomized speed
estimates or phone predictions. Tokenizer/template request and model-load overhead
are separate. The local native server closed after measurement; no phone was used.

## Recommendation and proposed next test — NOT APPLIED

Do not promote v2. Preserve all versions for reproduction and the existing app
defaults. Do not compensate with more reasoning/output tokens or another model:
the generator has not seen any answer request in this experiment.

The cheapest next candidate to DISCUSS with the owner is a direct bounded
whole-question group allocator for clearly compound requests, instead of another
question-rewriting/embedding patch: test up to2retrieved groups on those requests,
keep simple requests narrow, preserve dependencies and existing budgets, and use
zero extra part embeddings. This extends the branch that helped repair, but is
not proven for law or requests whose multiple parts share one article. It could
add distracting material, so it needs explicit single-article/multiple-part,
negative/applicability and context-precision checks before any generation.

This proposed selector is a further policy decision and has NOT been implemented.
The prior broad-context maternity error remains evidence against blindly supplying
more passages. A later passing context gate would still require separate approval
for a small LFM2.5answer stage with manual review of every actual final.

## Evidence and reproduction

Evidence: `artifacts/improvements/coverage-context-v2-2026-10-29-0001/`.
- `frozen-before-measurement.json`:47questions/labels, protected code/config/pack
  hashes,0completion allocation and fixed limits.
- `records.jsonl`:141actual contexts, request inputs/scores, source texts, metrics,
  states, token budgets and78historical compatibility checks.
- `summary.json`:failed gate, six omissions,0native completions,encoder counts.
- `source-capsule/`:exact harness and relevant source/config/pack inputs.
- `manual-context-review.json` and `QUESTIONS_AND_CONTEXTS_FOR_REVIEW.md`:human
  review material and assistant-only context findings; no independent endorsement.
- `analysis-complete.json`:final evidence hashes and stopped experiment status.

The harness is `scripts/coverage_revision_eval.py`; its output directory is
exclusive and intentionally cannot overwrite this run. Use a new versioned output
path in a copied harness for a deliberate reproduction, preserving this script.
No historical output, original knowledge corpus or owner final pack was rewritten.
