# M5b: Arabic admission and full-source retrieval, host only

## Owner scope correction (25 October2026)

The owner stopped corpus scaling/collection: test whether the product works
first. Full-corpus packs, large retrieval benchmark and broad source review are
deferred. The already-completed589article extraction/156rendered pages remains
an unaccepted collection artifact. No full-corpus pack/index was built; variant
and visual-workbench helpers were written but never executed. Do not continue
them under this instruction. Preserve prior failed extraction versions.

Proceed on the existing nine authentic articles only: new output contracts,
small fresh actual-model questions and transparent semantic review. Correctness,
question coverage and source support must be reported independently of machine
acceptance. The approved original phases below remain history/possible later
work, not authorization to resume scale work now.

Final bounded checkpoint: docs/m5/M5B_RESULTS.md. Original14records/13actual
generations on8questions,9articles. Required source IDs selected for all7supported
questions, but only2original machine accepts. General parser/GAP-language repair
replays8saved finals to4accepts with no generation and no rewritten claim. Exact
68-file old source capsule and original14blank human rows retained. Final full
suite1,343passes;15,046protected files unchanged. Observed scope/spurious-gap/
cap failures block usefulness acceptance and all dependent promotion/scale work.
The four no-pack controls are qualitative; country/context mismatch prevents a
clean Moroccan-law causal accuracy comparison. No new model/phone/publication.

Bounded answer-contract execution: ADR-012, separately pinned grounded-answer-v2
and quotes-research-v2, portable Arabic/English vectors, quantity provenance,
checked arithmetic, duplicate-reference diagnostics and explicit partial gaps.
Old profiles remain unchanged. First full regression1,329 passed; added Unicode
span and partial-source-export tests, then1,331 passed. SeenLC03 actual walk0001
accepted the correct eight-day source rule without the prior twelve/eight
contradiction. This does not isolate the prompt's causal effect from the new
validator and is not heldout accuracy. Eight new wordings on familiar articles
were frozen for the bounded product batch; fourteen requested tracks, actual
generation count may be lower due to admission. No full-corpus pack is used.

Owner authorization: 25 October 2026. Branch `m5b-labour-retrieval`.
This implements the supplied mission with the amendments agreed before work.
No Android port, default promotion, public push/release, owner final pack,
M5c two-call explanation/roles or ADR-009 general-chat routing is in scope.

## Existing path and compatibility

`runtime.PackRAG.answer` snapshots verified packs; `embedding.GraniteEncoder`
encodes the normalized question; `retrieval.retrieve` merges exact aliases,
FTS5 BM25 and cosine search using RRF, resolves conflicts, caps/deduplicates,
then calls `relevance.mark_relevance`. Uncalibrated candidates are exact-only.
Aliases use frozen Unicode normalization and word boundaries, not Arabic
clitic/reference parsing. Instrument aliases currently expand source targets.
The pilot is schema1.1/core1.1, 11 chunks, nine articles, uncalibrated. Five
supported questions blocked: LC05/07/15 rank1 in both; LC11 required articles
rank1/2 in both; LC16 rank1 sparse/rank2 dense. They are now SEEN regressions.

`grounded_validation` checks digit tokens/identifiers, citations, section syntax
and quote references. It does not parse Arabic number words, attribute user
quantities, check arithmetic or establish semantic entailment. `output` and
`generation_policy` enforce the separate literal QUOTES contract. Keep their
baseline bytes and profile configuration intact; introduce opt-in v2 contracts.

Kotlin equivalents (deferred): retrieval/Retrieval and query normalization;
kpack-registry/ManifestSchema and PackVerifier; generator-api/GenerationPolicy
and QuoteProtocol; grounded-runtime/Prompt, PackRag and OutputValidator.
New JSON vectors and version IDs must be portable without Python-only semantics.

## Dependency order and acceptance

0. Record full baseline, protect historical/source/default bytes, design/ADR.
1. Pure Arabic search normalization, bounded structural reference parsing and
   separate quantity extraction. Unit/JSON vectors cover positives, ambiguities,
   collisions, ranges, dialect flags and invalid/unsupported forms.
2. Opt-in signed development schema/retrieval and calibration. Small integrated
   verified-pack path first. Non-exact admission uses fitted pack data, not a
   guessed threshold or mutation of old results. UNCALIBRATED stays exact-only.
3. Full official-source extraction, discrepancy reports and visible page review.
   V1/V2/V3 signed development packs with actual token counts; no truncation.
4. Freeze >=120 developer questions before retrieval experiments; fit/validation
   split groups related paraphrases together. Measure 18 representation/method/
   morphology combinations, article all-required recall, MRR, passage recall,
   admission errors and timings. Independent held-out remains empty/pending.
5. New grounded/quote-research v2 contracts: explicit duplicate handling,
   protocol contamination, quantity provenance, bounded checked arithmetic,
   limited contradiction detection and partial answers. Old profiles unchanged.
6. Seen16 plus >=30 fresh developer questions frozen before generation, paired
   actual retrieval profiles and genuine model-only controls. Blank human review.
7. Final source/regression/contract/integrated audit and reproduction/results.

Every phase requires affected unit/contract/adjacent integration tests and full
regression before dependent progression; runtime changes additionally require an
actual model smoke. Preserve failed attempts with causes/retries. Use additional
repair commits where needed rather than pretending one phase never failed.

## Predeclared measurement safeguards

Corpus: same official Arabic consolidation dated 2021-02-09, SHA256
853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af.
Preserve raw extraction offsets and canonical text, footnote removal records,
article/hierarchy/page provenance, gaps/duplicates/suffixes and extraction defects.
Source edition is not present-day law. Independent legal/currency review pending.
Visual review is assistant review with explicit page/region and findings; do not
call uninspected articles verified. Flagged corruption blocks dependent corpus
acceptance if it cannot be repaired from actual page images.

The fixed Granite input limit is512. V1 long-article representations must expose
their window/aggregation policy and retrieval unit identities. No prefix clipping
or incomparable hidden extra candidates. V2/V3 split at verified boundaries and
fall back to explicit bounded spans when required, preserving canonical offsets.
Keep query/index normalization matched in authenticated metadata, not guessed.

Calibration fits on DEV-FIT; DEV-VALIDATION is disjoint by paraphrase group.
Select the highest recall operating point with fit candidate precision >=0.90;
if none exists, report the unmet target rather than lowering it after inspection.
Publish validation precision/recall and uncertainty even when poor. This is a
development objective, not a legal safety guarantee. Independent authorship is
provenance to review, never established by a boolean flag alone. Wrong-instrument
tests require a second clearly synthetic instrument fixture. Cross-article
coverage reports both any-hit and all-required coverage. Bootstrap by question,
not correlated candidate rows, with fixed seed and declared repetitions.

Numbers: search normalization is not quantity parsing. Preserve original spans,
value, unit and dialect/ambiguity status; refuse unsupported constructions.
Same number/unit does not prove correct subject, condition or legal scope.
Allow only explicit bounded arithmetic with sourced/user operands and checked
results; no general executable expressions. Repeated citations across different
sentences are valid; exact repeated quote references may be stably deduplicated
with raw output/diagnostic retained. Protocol checks target syntax, not ordinary
uses of words such as source. GAP validity is structural, not proof of coverage.

Historical pilot input guards currently bind then-current runtime sources.
Future execution must not pretend changed code is that old run. Preserve a
byte-exact source capsule before edits and validate historical records against
that capsule; new runs bind current sources and never overwrite old manifests.

## Baseline attempt

The first full suite runs under the restricted shell. If Windows temp ACLs fail,
retain its result and rerun unchanged with normal user access; do not diagnose
those fixture setup failures as product regressions. No tests are skipped.

## Phase1 execution

Baseline normal-access0002 passed1,137. Added language helpers and145 tests;
full language-regression0003 passed1,282/0failed. Contract0001 failed one test
that incorrectly expected an intermediate clitic form; the supported surface
and final guarded stem were correct. Regression0002 retained1failure when the
historical pilot guard noticed a new config file. `check` now has an explicit
archival source-capsule option, tested against tampering; default execution still
refuses changed sources. Exact51 original sources and15,046 protected files pass.
No historical manifest/result or old output-contract behavior changed.

## Phase2 execution to date

Explicit schema1.2/core1.2-host-research with pinned m5b-ar-v1 configuration,
signed development calibration and normalization integrity is implemented.
Instrument aliases scope source instruments; typed article references resolve
within that scope or fail ambiguous. Existing conflict/cap handling is shared;
legacy admission remains its unchanged default. New profile selection receives
only positively admitted candidates. Candidate diagnostics retain all retrieved
rows. Development mode is required; release CALIBRATED promotion is refused.

Admission contracts0001 passed153 tests. Regression0001 retained one legacy
error-message mismatch; restoring its exact original message fixed it.
Regressions0002 and0003 passed1,292 tests. The small real-Granite six-question
fixture fit precision/recall1.0, validation precision/recall2/3; this demonstrates
development overfitting, not a validated operating point. No threshold was
relaxed after validation. Full-corpus measurement is still required.

Walk0001 failed before inference because relative asset paths were interpreted
under the server binary directory. Launcher now resolves the asset root.
Walk0002 reached actual LFM generation and QUOTES_ONLY (numeric_not_in_cited_units)
with source bindings; its selection included rejected candidates under inherited
pool behavior. That finding prompted the opt-in admitted-only selection rule.
The0002 helper retained result/timings but omitted the rejected explanation's
final-only emission; do not claim that missing emission was preserved. The
helper now captures final-only output and exact selected evidence. Walk0003 is
the affected verification of this rule; its originals remain separate.

Phase2 closure: final admission-regression0003 passed1,292 tests. Walk0003
accepted the natural minimum-age question with only admitted Article143/S1,
correct fifteen-completed-years fact and source binding. Raw completed final,
selected evidence and exact source identities are retained; no hidden reasoning.
This establishes the small integrated path, not full-corpus precision or general
legal competence. All earlier failed/fallback attempts remain separately named.
