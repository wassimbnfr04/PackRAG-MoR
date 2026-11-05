# French PackRAG development results, 28 October 2026

The real retriever now supplies the evidence in a working experimental French host
path. Four focused pilot answers get the requested core information right. Three
are fully adequate under assistant source review; one adds an underqualified
procedural detail. This is **not** full product, independent legal, fresh-quality
or Android acceptance. The earlier broad-context answer was materially wrong and
is retained alongside the repaired run.

Read every exact question, actual answer and actual selected source in
[`ACTUAL_ANSWERS_FOR_REVIEW.md`](../artifacts/improvements/french-integrated-2026-10-27-0001/ACTUAL_ANSWERS_FOR_REVIEW.md).
It includes a blank independent-review worksheet. No comparison with target answer
strings or model judge determined these content judgments.

## What entered the runtime

The evaluator calls `PackRAG.answer(Query(question, fixed_test_date, MA))`. It does
not pass article IDs, expected answers, gold passages or query vectors to the
runtime. The fixed date is legacy API/document-test scope, not a current-law claim.
The question is embedded by real pinned Granite; real SQLite FTS/dense retrieval
and RRF build the candidate pool; runtime admission/selection supplies the prompt.
The evaluator records selected text only **after** this path has executed.

The path is:

question -> verified active development KPack -> Granite/FTS/dense retrieval ->
explicit development admission -> mandatory-companion selection -> LFM generation
-> actual reasoning removal -> citation/quantity/truncation checks -> runtime state
-> separate human-readable source review.

All questions are natural French, without an article-number lookup shortcut.
The runtime records its original relevance-gate flags and complete ranked-pool
metadata. Expected article labels are retained only in the evaluation fixture for
measurement/review. They are not consulted by admission or prompt selection.

## Source and pack boundaries

Owner input: `../Code_du_travail_Maroc_FR/articles`. Use only articles 13, 14, 143,
152, 161, 184, 205, 231 and 232 in this local test fixture. The owner's 589-entry
collection and final pack remain untouched. No full-corpus embedding/build was run.

Verify the nine files against the supplied checksum manifest and their JSON body
metadata. Windows text files use CRLF; compare CRLF/LF only when checking the JSON
body, while retaining the original full file bytes as canonical evidence. A first
attempt rejected this transport mismatch; the repaired capture passes tests for
both line-ending conventions without changing source words.

Whole original articles keep their conditions and exceptions together. All nine
fit Granite's input limit; the maximum actual embedding input is 262 tokens. No
prefix clipping, translation, paraphrase, invented semantic label or selected gold
sentence is used. The schema1.1 local development fixture is 35,827 bytes. Its
ephemeral test signer is not the source publisher; no private seed is persisted.
Sources are not falsely labelled synthetic/CC0, and redistribution permission is
not asserted. The fixture is not the owner's final knowledge pack.

The collection identifies Ma Loi extraction, Adala comparisons and a 2011 reference
consolidation. Collection in2026 does not certify current-law coverage. French
article231 says `moins de dix-huit ans`; previous Arabic age expectations are not
gold for these French tests. Provenance/pages remain available in the input audit;
this is source preservation, not independent legal certification.

## What was measured before generation

Eighteen frozen natural French queries cover twelve supported and six unsupported
questions. On this **tiny nine-article corpus**, the required article ranks first
for all twelve supported queries. This is not a full-corpus Recall@K benchmark.

The existing UNCALI policy admitted none of the twelve. This demonstrated a query
restriction even when retrieval found the right passage. No threshold was secretly
rewritten in the source pack. The first explicit development profile instead
permitted at most three ranked roots; its first actual answer then exposed noise
from unrelated roots.

The repaired, separately identified development profile keeps uncalibrated roots
within0.025 cosine of the best retrieved uncalibrated candidate, at most three
roots in actual fused order. Exact/already admitted roots survive. Required
parent/requires/annotation/conflict companions stay mandatory even at lower scores;
missing or over-budget requirements reject. This rule contains no article names
or legal rules. Old profiles remain available.

Seen-query replay retained all twelve required source sets and reduced supplied
positive-question context from36 articles to15. Labelled useful context hits remain
13, so descriptive scope precision rises from36.1% to86.7%. These are **pre-token
selection development measurements**, not final-answer scores or held-out tuning.
The0.025 window followed the observed failure and is not independently calibrated.
All four out-of-topic questions still admit context. Relative score filtering
does not establish absolute relevance or claim answerability.

## The five actual native calls

One broad failure and four focused pilot calls were run. No direct supplied-context
comparison or new Qwen call was run. LFM2.5-2.6B QAD-Q4_0, its template and the pinned
CPU runtime remain unchanged. Native commit:
`19e28a27702117d8f2eb16b825b9a308111f67d9`; eight CPU threads, GPU layers zero,
temperature0, repetition penalty1, no prompt-cache reuse. Exact hashes/settings are
in each frozen source capsule and the machine review summary.

Keep context3,072, prefill<=1,024, total output<=2,048, reasoning<=1,024. Actual
emitted IDs establish token counts and closing partitions. Initial hidden reasoning
is not saved. Every focused call ends at EOS before the reasoning cap; none is
truncated. The broad failure hits its reasoning partition cap as well as receiving
irrelevant sources; those causes were not independently separated in that first
run. The focused repeat keeps the same generation settings.

| Actual run | Selected articles | Prefill | Emitted | Reasoning partition | Host answer wall | Original runtime state |
|---|---|---:|---:|---:|---:|---|
| Broad FR02 maternity | 152,231,161 | 965 | 1,231 | 1,025 | 51.439s | ANSWER_ACCEPTED |
| Focused FR02 maternity | 152 | 527 | 565 | 425 | 24.079s | ANSWER_ACCEPTED |
| Focused FR01 probation | 14 | 656 | 973 | 879 | 38.872s | ANSWER_ACCEPTED |
| Focused FR12 agriculture | 184 | 714 | 594 | 526 | 27.503s | ANSWER_ACCEPTED |
| Focused FR14 seniority/limit | 232,231 | 776 | 1,015 | 723 | 41.329s | OUTPUT_REJECTED |

These are single-run host request walls after model/encoder setup. They exclude
cold application startup and do not measure phone latency, memory, energy or UI
time-to-first-token. Focused outputs total3,147 tokens, with2,553 in the reasoning
partition: about81%. Token volume is therefore an important measured host cost;
no claim about the phone's hardware bottleneck follows without phone measurements.

## Source-based findings

| Case | Correctness and requested completeness | Citation support | Whole-response adequacy |
|---|---|---|---|
| Broad FR02 | Correct maternity opening, then wrongly treats annual leave as a more-favourable maternity substitute | IDs/numbers pass; the relationship is unsupported | **Material failure**; remaining broad pilot stopped |
| Focused FR02 | Preserves medically certified pregnancy, fourteen weeks and more-favourable contractual/collective/internal provisions | S1 supports the actual claims | Adequate |
| Focused FR01 | Three months for cadres versus fifteen days for workers, one renewal, possible shorter periods; no invented prohibition | Complete article14 supplied as S1 | Adequate; `beneficient` is loose wording without changing the stated duration |
| Focused FR12 | Correct2,496 annual agricultural hours; correctly says no agricultural weekly figure is supplied | Both requested points bound to S1 | **Not fully adequate:** extra daily-authority explanation omits required consultation |
| Focused FR14 | Correct1.5-day increment per complete five-year period, continuous or not; thirty-day total cap; explicitly declines to invent a claim deadline from it | Relevant clauses cite S1; absence observation limited to supplied S1/S2 | Content adequate; layout-only original rejection |

FR12 was allowed only to continue to the separate deadline diagnostic because its
requested core was correct and it did not assert unilateral authority. Its omitted
extra qualification still counts against strict whole-response adequacy. An
independent reviewer may judge the severity differently; it is not hidden or
counted as a full pass. This does not promote the profile.

The first broad answer is a concrete counterexample to treating `ANSWER_ACCEPTED`
as semantic correctness. Numeric provenance cannot establish that a duration cap
is a deadline, or that two different benefits are interchangeable. Manual source
review remains necessary for these development judgments.

## False-rejection repair, with no new inference

FR14 contains an isolated `Explication des points demandés :` label. All its factual
paragraphs cite actual supplied sources, but the original validator also demanded
a citation on that non-claim label. Keep the original rejection immutable.

Versioned `plain-grounded-fr-v2` exempts only a finite list of structural labels,
not arbitrary/factual headings, and returns the original final text unchanged.
It also strengthens number checks: a paragraph must use quantities supported by
its **own cited sources**, rather than a source cited elsewhere in the answer.
French word/digit/fraction/unit parsing and safeguarded user attribution remain.
The new profile explicitly records French locale; older metadata is preserved.

Final-only validation is separate from reasoning removal. Saved-final replay uses
the already verified actual emission boundary and never invents a reasoning token.
Replaying the five saved final/source pairs changes only FR14's contract state to
accepted. It does not regenerate a response, rewrite claims or improve the first
broad semantic failure or FR12's completeness. New replay sources are preserved;
the initial replay source capture was hash-verified after replay and before later
metadata edits, explicitly labelled rather than described as a pre-run freeze.

## Security and architecture tradeoffs

- Remove the uncalibrated-natural-query veto only on an explicit host development
  profile. It needs constructor opt-in; release/legacy defaults are unchanged.
  Original gate flags and development warnings are retained. Unrelated context
  remains possible, especially unsupported questions.
- Replace generated ANSWER/QUOTES/JSON protocol burden with a separate plain French
  output profile. Keep citation, quantity, source identity, truncation and control
  checks. This does not add semantic verification.
- Exempt only non-claim section labels in the versioned validator; strengthen
  paragraph quantity binding. Factual headings still require support/citations.
- Keep safe archives, verified bytes, database/index compatibility, immutable source
  snapshots, required companions, identity/mutation checks and bounded generation.
  No publisher-authenticity or current-law claim is manufactured.
- No app model, Android default, driver, mobile-data setting or final owner pack was
  changed by these host quality improvements. No publication was performed.

## Verification and remaining work

Source/format tests, French quantity/decoder/interface tests, adjacent real-format
runtime integration and whole-repository regressions pass at the recorded gates.
The latest final-validation gate is **1,512 passed** in `regression-0005.xml`;
preceding `regression-0004.xml` has1,511 passes. Failed attempts remain: a sandbox TEMP setup
issue and one new generic budget-error classification, repaired before progression.
No broken software gate was knowingly advanced to native testing.

Still required: the frozen new development-answer/unsupported gate; repair any
remaining completeness failures; matched genuine model-only controls and repair
scenarios; normal conversation without packs and real bounded history; French
Android contract/runtime/UI integration; physical latency/memory/throughput and
regression/parity acceptance. The current installed Android app does not acquire
these host features merely because host tests pass. No phone speed is inferred.

ADB currently cannot expose a usable Samsung serial. Windows shows the USB/ADB
interface; a controlled daemon-only backend comparison changed LIBUSB/empty-list
to native LIBADBUSB/`(no serial number) offline`. Driver service is WINUSB; the log
shows transport read/write failures. No ADB clients/phone tests were running during
that comparison. No driver reset, USB configuration or mobile-data change occurred.
This connection failure precedes PackRAG inference, so it does not diagnose app RAM
or hardware performance. Host work can continue independently.

## Evidence locations

- `artifacts/improvements/french-source-2026-10-27-0001/`: preserved inputs, failed
  capture log, five source contracts, actual embeddings and tiny local test fixture.
- `artifacts/improvements/french-retrieval-2026-10-27-0001/`: frozen18 questions,
  actual vectors, full ranked candidates and original zero-admission results.
- `artifacts/improvements/french-integrated-2026-10-27-0001/`: append-only five-call
  ledger, each native source capsule, exact finals/sources, individual reviews,
  selection replay, validation-only replays and regression XML/logs.
- `pilot-source-review-summary-0001.json` in that directory: model identity, record
  hashes and correctly separated content/completeness outcomes.
- `artifacts/improvements/phone-transport-2026-10-28-0001/`: backend/driver/device
  observations. Phone instrumentation did not run.

Folders dated27 October continue into28 October; raw runs were not renamed or
rewritten after midnight. The separate improvement checkout remains authoritative;
the original M4 checkout and historical research evidence remain preserved.
