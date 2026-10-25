# M5b bounded product check: results and implementation journey

**Decision: the host path works mechanically, but reliable expert explanations are not accepted. Do not promote.** The owner stopped corpus scaling; this report uses only the existing nine official Arabic articles, not the full Labour Code.

The source is the fixed Adala consolidation dated 9 February 2021. This is not current 2026 law verification, an owner final pack, independent legal review or a heldout benchmark. Eight new question wordings use familiar articles/rules and are DEVELOPMENT data.

## What actually ran

- Eight integrated grounded requests, seven actual generations; the unsupported wage question stopped before invocation.
- Two quote-selection comparisons and four genuine model-only controls: fourteen records / thirteen actual batch generations.
- One earlier seen LC03 v2 smoke accepted the correct eight-day notice rule; two earlier phase2 actual walks established/corrected admission/selection.
- Eight saved finals were revalidated after a parser-only repair; **zero additional model generations**. Do not present replay states as a fresh benchmark.
- Final full regression: 1,343 passed, zero failures/errors/skips. All 15,046 protected historical/default/Android files and the owner edit are unchanged.

## Automatic states, separate from meaning

| Grounded state (8 questions) | Original actual batch | Current-validator replay |
|---|---:|---:|
| ANSWER_ACCEPTED |2|4|
| QUOTES_ONLY |3|2|
| OUTPUT_REJECTED |1|0|
| GENERATION_UNUSABLE |1|1|
| NO_RELEVANT_EVIDENCE |1|1|

These are delivery/contract states, not accuracy scores. The two newly admitted explanations are the **same original emissions** for P02/P05; their raw text was not changed. P01 now falls back to a verified quotation because its English GAP fails language compatibility, rather than being entirely rejected.

All seven supported questions selected their pre-frozen required article IDs; the one unsupported question was blocked. This small fixture includes exact references and two natural no-ID supported questions. It is not evidence of full-corpus recall or release calibration. The six-case development fitter had training precision 1.0 but separate development validation precision 2/3; no threshold was relaxed after validation.

## Case-by-case assistant source reading

| Case | Original → replay state | Meaning/coverage diagnosis |
|---|---|---|
| P01 | OUTPUT_REJECTED → QUOTES_ONLY | Raw answer correctly distinguishes two-day daily-paid and eight-day monthly-paid notice under the supplied premise. It then invents an English GAP saying the question does not establish payment categories, although it explicitly does; the GAP also ends in stray script/protocol fragments. Withholding the explanation remains appropriate. Original rejection was gap wording; repaired validation returns quote-only for the GAP language mismatch. |
| P02 | QUOTES_ONLY → ANSWER_ACCEPTED | Raw answer recovers month-and-half for the CDI employee and one day per work-week capped at two weeks for CDD under six months. Opening wording mixes the employee heading with an unasked cadre category; the last summary omits the cap already given earlier. Original quantity rejection was an inflected/noun-before-number parser defect (يوما واحدا / بيوم واحد), not an incorrect value. Revalidation accepts it after the general language repair. Not an independent legal adequacy approval. |
| P03 | QUOTES_ONLY → QUOTES_ONLY | Raw14<15 conclusion is supported, but it writes bare S1 in prose, says current age rather than explicitly attributing14 to the user, and appends irrelevant English GAP text about daily-age calculations with protocol/foreign-script contamination. The validator originally reported identifier_not_in_cited_units; per-line diagnostics also expose absent user attribution. The language guard now returns quote-only. Do not count the entire raw output as a clean correct answer. |
| P04 | ANSWER_ACCEPTED → ANSWER_ACCEPTED | The fourteen-week/medical-certificate facts and conclusion that a more-favourable provision is allowed are supported. But تلغي الإجازة المعتادة and تُستثنى منه الإجازة المعتادة are misleading/ambiguous about cancellation versus applying a more-favourable protection. Automatic acceptance does not settle this scope problem; it needs clearer wording and independent legal review. |
| P05 | QUOTES_ONLY → ANSWER_ACCEPTED | Raw explanation directly rejects deducting breastfeeding time from pay or ordinary rest, identifies paid working time/independent rest, twelve months after return and half-hour morning plus half-hour afternoon. It does not invent remedies. The source itself calls the combined duration هذه الساعة. Original rejection came from missing noun-before-number/demonstrative singular-hour parsing, not an invented extra hour. Revalidation accepts the unchanged actual emission. |
| P06 | ANSWER_ACCEPTED → ANSWER_ACCEPTED | Correctly assigns 44 weekly / 2288 annual to non-agricultural work and 2496 annual to agricultural work; it does not invent an agricultural weekly number. However the opening نعم is ambiguous against a question asking whether 44 also applies to agriculture, and the answer repeats facts, adds unasked historical wage-reduction material and blurs the crop/regulation scope. Needs a direct qualified response; do not call it a clean expert explanation merely because accepted. |
| P07 | GENERATION_UNUSABLE → GENERATION_UNUSABLE | Both required articles were retrieved/admitted/selected. Generation exhausted the frozen 1536-token ceiling without a completed final; no private reasoning was saved. This is a real generation usability failure, not an admission miss or a scored wrong legal answer. Neither a partial supported answer nor the required gap was delivered. |
| P08 | NO_RELEVANT_EVIDENCE → NO_RELEVANT_EVIDENCE | The nine fixed 2021 edition articles do not supply the requested 2026 hourly minimum-wage amount. NO_RELEVANT_EVIDENCE prevented model invocation. This is the expected pack-evidence boundary, not a model abstention or proof about current law. |

This is assistant review, not independent human/legal scoring. The human sheet retains 14 rows with every judgement/reviewer field blank. The accepted P04 cancellation wording and P06 opening/scope still require revision; numeric/citation compliance cannot establish entailment.

## Model-only controls and comparison limits

- **P02:** Model-only does not supply the requested probation durations and drifts into generic termination/property/tenant obligations. This is an inadequate answer to this question; no external legal correctness is inferred.
- **P05:** Model-only already gives the broad no-pay-deduction conclusion, including a generic Morocco mention. It does not explicitly establish independence from ordinary rest or the specific source rule. Do not falsely claim the model-only answer missed every correct fact.
- **P07:** Model-only explicitly assumes Saudi law, not the Moroccan source scope. It supplies figures outside the benchmark and correctly requests financial inputs for net salary, then gives an illustrative example. Missing matched country metadata confounds legal-source attribution; this is not a fair Moroccan factual-accuracy control.
- **P08:** Model-only appropriately declines a precise2026amount and asks for official verification rather than guessing. This is useful uncertainty behavior, not failure.

Controls use the same frozen weights/template/caps and genuinely answer without article text, rather than forced no-pack abstention. However system/decoding contracts differ and the model-only question does not receive the pack runtime’s Moroccan country/date/instrument context. P07 shows this confound explicitly. Do not infer a causal accuracy gain or Moroccan-law score from these four qualitative controls. A future comparative study must match that scope metadata.

The P05 quote selector falsely abstained despite receiving supporting Article 161. A select-first design is worth testing, but this result prevents claiming it is already a dependable fix.

## Confirmed repairs and remaining failures

Implemented opt-in schema1.2host research compatibility, signed DEVELOPMENT_CALIBRATED parameters, Arabic structural-reference/instrument scoping, normalization integrity, and an admitted-only generation pool. Legacy UNCALIBRATED exact-only behavior and M4/grounded-v1configs remain unchanged. New language handling is bounded and not complete Arabic/Darija understanding.

New output profiles add stable duplicate-reference diagnostics, explicit partial gaps, bounded source/user/checked-arithmetic quantity provenance and limited contradiction/protocol checks. Shared Arabic/English vectors exist for later Kotlin port. Raw final-only emissions and source bindings are retained; hidden reasoning is not exported.

After the batch, source traces identified missed accusative واحدا and noun-before-adjective measures, plus the source’s demonstrative هذه الساعة. A general quantity-language repair restored those declared forms and preserved measurement units. GAPlanguage now follows the question-language contract. The first repair test run caught confusion between the first letter of واحد and conjunctionو; that failed record is retained and corrected. No question-specific answer cache, substantive claim rewriting or threshold change was used.

Remaining: spurious unsupported-gap claims, poor user-attribution/protocol adherence, misleading legal scope wording, irrelevant/repetitive explanation, false quote-selection abstention and one1536-token generation exhaustion. These are product-quality failures even with passing software tests. Do not add more corpus volume to hide them.

## Durable journey and scope correction

1. Baseline restricted attempt failed Windows temp ACL setup; unchanged normal-access run passed 1,137.
2. Arabic language/FTS/reference/vector contracts passed with full 1,282 regressions; historical source guards now explicitly verify the original51-file capsule rather than asserting old runs used new code.
3. Signed admission/instrument-scope path passed 1,292 regressions. A relative server path failed before inference; resolved-path retry exposed overbroad selection. The admitted-only retry accepted a natural minimum-age answer. Small calibration validation weakness remains explicit.
4. Before the owner correction, full-source extraction attempts revealed a dropped small heading 517 and table borders mistaken for footnotes. Corrected collection contains 589 articles / 156 rendered pages, but it has no completed visual acceptance and no full-corpus pack/index. The owner then stopped scaling. Variant/workbench helpers were prepared but never executed. This material is deferred, not part of the product benchmark.
5. New bounded v2contracts/adjacent runtime checks passed, then 1,331 regressions and the actual seen LC03smoke. Eight new wordings were frozen before the 13-generation product batch; adding harness scope/tampering tests brought the pre-repair full suite to 1,333.
6. Preserved an exact 68-file source capsule before repair. Revalidated eight saved finals without new inference, then final 1,343 regressions passed. Original 14 records, source evidence and human sheet remain unchanged.

## Reproduction and exact evidence

Use new output directories for every run; old frozen inputs intentionally refuse the changed current source. The completed experiment binds its old source capsule. That capsule contains the hashed Python/config sources, not a standalone project: restore it over a complete repository checkout with the unchanged schema/assets, and use an absolute assets path when reproducing the old run. No push/release occurred.

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5b_answer_smoke --assets-root '..' --out artifacts/m5b/answer-v2-walk-0001
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5b_product_check --dataset artifacts/m5b/small-product-questions-0001 --freeze
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5b_product_check --dataset artifacts/m5b/small-product-questions-0001 --out artifacts/m5b/small-product-run-0001 --assets-root '..'
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5b_revalidate_small --run artifacts/m5b/small-product-run-0001 --dataset artifacts/m5b/small-product-questions-0001 --capsule artifacts/m5b/small-product-source-capsule-0001 --out artifacts/m5b/small-product-revalidation-0001
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m pytest product/tests tests -q
```

- [Exact questions, selected text and original outputs](../../artifacts/m5b/small-product-run-0001/ANSWERS_FOR_REVIEW.md).
- [Frozen data/input hashes](../../artifacts/m5b/small-product-questions-0001/FROZEN_INPUTS.json).
- [Original model records](../../artifacts/m5b/small-product-run-0001/records.jsonl).
- [Revalidation states/provenance](../../artifacts/m5b/small-product-revalidation-0001/records.json).
- [Blank human review sheet](../../artifacts/m5b/small-product-run-0001/human-review.csv).
- [Assistant review](../../artifacts/m5b/small-product-review-0001/assistant-review.json) and [final audit](../../artifacts/m5b/small-product-review-0001/FINAL_AUDIT.json).
- [Design/journey](M5B_DESIGN_NOTE.md), [ADR011](../adr/ADR-011-m5b-host-arabic-retrieval.md), [ADR012](../adr/ADR-012-bounded-grounded-contract-v2.md).

Final owner packs, full-corpus work, independent relevance/legal/currency review and Android port/parity/device acceptance remain deferred. General chat without a pack remains separate pending ADR-009 work. The current M4 mobile app/default is not this experimental host profile.
