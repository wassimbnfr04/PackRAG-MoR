# ADR-022: Integrated French explanations with explicit development admission

Date: 2026-10-27. Status: host software/integrated pilot complete; quality gate open,
no promotion. Final report: `docs/FRENCH_INTEGRATED_RESULTS_2026-10-28.md`.

The owner explicitly requires questions to enter PackRAG normally and the retriever
to supply evidence. No supplied/gold-context generation bypass is permitted.
The French fixture ranked the required article first for all twelve supported
natural questions, but UNCALI blocked every one before generation. Merely testing
a direct generator would not fix that demonstrated application restriction.

Add an opt-in host development admission profile, disabled by default and requiring
an explicit constructor flag. It uses the actual merged retrieval order: at most
three roots, from existing admitted candidates or uncalibrated development packs.
Retain required declared conflict/parent/requires/annotation companions atomically;
missing or over-budget requirements fail closed. Do not use expected article IDs,
gold labels, source prose supplied by the evaluator or guessed semantic roles.
Record original gate flags, ranked-context admission and the lack of calibration.
This removes the calibration prerequisite only on the explicit development path;
it is not a declaration that rank establishes relevance or answerability. The
legacy and focused calibrated paths and release defaults remain reproducible.

Add a separately identified plain French grounded profile to the real host runtime.
It uses the same frozen LFM/template/native implementation, source snapshots,
bounded selection and output checks; remove only the generated ANSWER/QUOTES JSON/
protocol burden. The model emits explanations with source IDs; the runtime removes
reasoning and validates truncation, controls, citations and quantity provenance.
French number words/units need opt-in parsing, preserving older parser defaults.
Contract acceptance remains explicitly distinct from semantic source fidelity.

Start with correctness, not speed tuning: context 3,072, prefill at most 1,024,
total emission at most 2,048, reasoning at most 1,024 as in the stronger historical
French diagnostic. Native counts must verify those budgets. Phone tuning comes
after source-based quality and a measured physical path, not assumed model size.

Validation: unit/interface tests, source-format/adjacent runtime integration,
regressions, then a real natural-question walking smoke through PackRAG.answer.
Only after that smoke passes: four development failure categories, with frozen
questions and actual selected sources published; stop dependent testing on a
materially wrong accepted answer. No Qwen adapter or eight-call direct comparison
is currently being built. Fresh/Android acceptance remains a separate gate.

Security tradeoff: uncalibrated ranked context can be unrelated; the output/model
may still hallucinate. Keep this warning explicit and evaluate unsupported cases.
No weakening of byte integrity, safe archives, SQLite/index checks, source ownership,
active identity consistency, required companions, control-token or truncation checks.
Do not label the owner's collection official/current, build their final pack or
publish source data. This profile is an experiment until its quality gates pass.

## Observed failure and versioned repair (2026-10-28)

The first real `PackRAG.answer` smoke completed, 965 prefill/1,231 emitted tokens,
about 51.439s host end-to-end, initial reasoning partition 1,025 (budget forced).
Retrieval ranked the maternity article first, and automatic broad admission also
supplied annual-leave and breastfeeding articles. The final correctly stated the
fourteen-week rule but then falsely treated annual leave as a favourable substitute
for maternity leave. Citation/quantity contracts accepted it. Source review failed,
the other three pilot calls were stopped, and all first-run bytes remain immutable.

Keep `development-ranked-context-v1` reproducible. Add the explicit experimental
`development-focused-context-v2`: preserve existing admitted/exact roots, and admit
uncalibrated roots only within 0.025 cosine of the best retrieved uncalibrated score,
still at most three roots in actual fused order. This is a generic relative-score
filter, not a legal rule, semantic oracle or calibrated confidence threshold.
Required parent/requires/annotation/conflict companions remain exempt from root
score filtering and mandatory in selection. No source IDs, expected answers or
article labels enter this decision. The fixed development window follows the
observed contamination case; do not claim independent tuning/validation.

Replay on eighteen already-seen French queries retains all twelve supported required
articles and reduces positive-question scope from36 articles to15. Labelled useful
context hits remain13, so descriptive precision36.1% becomes86.7%. This is before
token-budget selection, not an actual final-answer or scale metric. All four
out-of-topic questions still admit context: relative filtering does not establish
absolute relevance or answerability. Sixty-one focused contracts pass, including
low-scoring required companions and unchanged legacy admission.

After full regression, allow **one** versioned integrated repeat of FR02 with the
same model/template/generation policy and budgets, changing admission only. If
source review passes, run the other three pilot questions one at a time with a
source-review gate between them. Total allocation across broad failure plus focused
repair is five native calls (one broad, up to four focused), no automatic retries.
No direct supplied-context or Qwen comparison was run. Failed source review is
`smoke-review-0001.json`; replay and raw actual outputs are versioned artifacts.
