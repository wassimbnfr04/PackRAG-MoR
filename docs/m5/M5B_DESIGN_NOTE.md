# M5b: Arabic admission and full-source retrieval, host only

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
