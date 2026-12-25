## GPU follow-up complete — 17 November 2026

Requested additional GPU testing is complete. Existing local Vulkan runtime offloaded real layers on the S24, including31/31 in short and real6144-context execution. No GPU configuration passed the actual-answer gate. Corrected CPU control answered the retrieved question correctly; default partial GPU produced an unrelated capped essay; substantial partial GPU with no-host crashed with a device-loss/Adreno fault-reporting trace; full GPU with small batches exhausted1024 tokens without a finalized answer. These are isolated model-only tests, not an updated GPU APK. Single-prompt evidence does not establish broad model accuracy or all possible GPU implementations.

The installed APK is unchanged, SHA2569776e77faa908a4cee8bc30a3735ab64d122d2bc5960ba26607de5fa95c20692, CPU6/GPU0. Its private model and pack remain. This experiment's temporary shell runtime/model directory was removed and the app reopened. No tests remain running for this task. Full exposed answers, allocation/timing evidence, failed framing attempt, crash symbolization, scope and stopping decision are in `artifacts/s24-gpu-2026-11-17-0001/RESULTS.md`. Any compatible GPU-runtime development is separate work requiring correctness/stability before integration.

## GPU follow-up work log — superseded by completion above

The owner requested additional actual GPU testing after the CPU6 handoff. Eight bounded screening configurations completed on the S24 with the existing local Vulkan runtime and same model. Real offload is confirmed in verbose logs and KGSL counters. Full 31-layer offload completed at batch64/microbatch32; all GPU screening times exceeded CPU6 in this separate runtime. Confirmation and exact retrieved-prompt CPU/GPU comparison are now running. Installed product remains unchanged. Evidence is `artifacts/s24-gpu-2026-11-17-0001/`; final review and cleanup remain.

## Current demo checkpoint — 17 November 2026

S24 Ultra execution and CPU/GPU investigation completed in this demo fork. Installed debug APK uses six CPU threads and zero GPU layers. One real supported question passed twice in 130.341 and 136.237 seconds, source navigation passed, and one unsupported repair question returned insufficient evidence in 94.752 seconds. The historical same-answer S22 measurement was 299.702 seconds and the S24 four-thread run was 180.276 seconds. This is a narrow sequential device comparison. All 110 Android JVM tests passed and the final composite device test passed. The output validator, six-chunk selection and 6144 context remain unchanged. Prior copies and historical evidence are preserved.

GPU acceleration is unresolved. Partial offload completed in a separate runtime, full offload crashed, and the eight-thread JNI probe remained incomplete. Neither maximal hardware utilization nor broad answer accuracy is claimed. The verified six-thread app and private assets remain on the phone; temporary shell benchmarks were removed. Full answers, evidence, timings, review and limitations are in `artifacts/s24-2026-11-17-0001/RESULTS.md`. No more inference is running for this task. Next action is user demo use, with any further GPU work treated as a separate bounded task.

# PackRAG implementation through M4

Labour development-pack mission0–12delivered locally. Final1645tests pass,
1056actual retrieval/context records,0generatedanswers;French-source evidenceonly.
App/UI/question/answer-language policy unchanged. Handoff:
docs/handoff/LABOUR_PACK_HANDOFF.html;FILES_CHANGED.csv;WORKLOG.md.
5enriched+5compatible testpacks;largest7.12MB. French Recall4L3=90.23%,
completecontext46/58. L4candidate expansion NOTpromoted(41/58);9known586
namespace conflicts flagged. Owner/independent semantic review remains pending;
no legal currency/expertise,answer quality orAndroidreadiness claim. No push.
Next:owner source/annotation review anddiscussion before anynewpolicy/model/
budget/Android change. Generalchat/history andoldprojectmilestonesremainheld.

Phase11complete:1056actual contexts(132frozen probes×8ablations),0answers.
French Recall@4L0=86.21%,L3=90.23%;complete required context43/58to46/58.
L4combined regresses to41/58;DO NOT PROMOTE candidate expansion. Unsupported
experimental context8/8,old exact gate0/8;no sufficiency/answer quality claim.
1644regressionspass. French-only source rebuild1112relation rows matchesactive
data exactly;Arabic archival input nowopt-in,not mandatory. Next phase12final
offline handoff assembly/visual verification;draft renderer contracts pass.

Phase10complete:5signed enriched1.3packs+5strict legacy1.1projections built;
all600canonical chunks equal perlayer. Largest enriched pack7120667bytes.
1637regressions pass;authentic tampering/unknownobjects/references rejected.
Old reader/defaults unchanged. Next phase11frozen132query layered evaluation,
actual native prompt budgeting,0answer completions. Active sources French only.

Phase9complete:100French-source rule REVIEWcards,142literal quantitycandidates;
all substantive fields link exact spans. Subject leads explicitlyUNPARSED,
no semantic applicability/owner approval claimed.1632regressions pass.
Next phase10strict enriched1.3builder+legacy projections.

Phase8complete:58French-source topic candidates cover588canonical bodies;
core/related/source-hierarchy/linked candidate roles separate.0mandatoryorowner
verified.1629regressions pass. Next phase9source-span rule cards.

Phase7complete:600French-source search cards,3600template questions,4800actual
search vectors;60assistant source reviews,limitations/errors logged.0native
completions.1627regressions pass;pre-existing product/user filesunchanged.
Next phase8topic candidates. Cards are search aids,not legal summaries/evidence.

Phase6complete:98search-only aliases/24concepts,ALLanchored to French articles.
Multilingual query aliases do not change canonical evidence,app language or model.
French phrase-order bug found in smoke,repaired,preserved.1623regressionspass.
Next phase7offline search cards;French corpus is sole active source.

OWNER CLARIFICATION:French SOURCE ARTICLES,not French-only PackRAG. The active
pack evidence remains the owner-collected French corpus. Do not restrict app/UI,
question or answer language.132multilingual French-source probes remain primary.
Earlier Arabic corpus comparison is archival only,not active canonical evidence.
Undo the unnecessary French-only lexical restriction;no app code was changed.

OWNER SCOPE UPDATE:French only from this point. Use owner-collected French
canonical articles,questions,cards,lexicon and layer evaluation. Earlier Arabic
comparison and132multilingual freeze remain archived,not the active benchmark.
No further Arabic/Darija development or inference. Preparing French-only freeze.

Phase5complete:2092FR/ARsource-bound reference/penalty/definition/delegation/
qualification candidates;blank owner review CSV;0mandatorylinks. Arabicprefix
parser failure repaired/preserved.1618regressions pass. Next phase6FTS-onlylexicon.

Phase4complete:600source-bound units from588bodies;max exact-profile input439
Granite tokens.9oversized articles split;256notice separate. Signed L0/L1packs
build,strict legacy load/retrieval smoke passes;1614regressions pass.132developer
questions frozen before cards(120paired+8Darija+4article-ID);independent sheetempty.
Next phase5typed relation candidates and review queues. No answers generated.

Phase3complete:589Arabic records hash/range-bound to historical snapshot;483
divergent candidates,105no-signal-difference candidates,1French body missing(256).
1604tests pass. Counts are heuristic review flags,not legal differences. Next
phase4structural units,actual token lengths,frozen dev queries and early L0/L1.

Phase2complete:135PDF hierarchy nodes,589exact leaf assignments,97boundary PNGs.
1598regressions pass. Two false inline headings caught before acceptance; failed
outputs preserved. Visual samples documented in hierarchy-review.json; no owner
verification. Next phase3:hash-verified Arabic reuse and edition comparison.

## Active mission: full layered Labour Code pack, 2026-10-29

Phase1complete:605payload checksums and full ZIP equivalence verified;589records,
588canonical statutory texts+256editorial notice;declared32note and278supplement
preserved.43910words,median61.5,p90=130,9oversized articles.1590tests pass.
Outputs:corpus/labour-code/extracted/articles_fr.jsonl,reports/ingest.json.
Next phase2PDF hierarchy,all article mappings and rendered boundary images.

Owner approved starting from ../Code_du_travail_Maroc_FR/. Local branch
labour-pack-v1created; no push. Phase0design/ADR-030/source ledger/worklog ready.
Fresh baseline1573tests passed50.22s,0failures/errors. Initial dirty working state
and user edits preserved in artifacts/labour-pack/2026-10-29-0001/.
Mission:docs/labour-pack/MISSION.md; design:docs/labour-pack/DESIGN_NOTE.md.
Next phase1: verify every supplied checksum and589entries before extracting.
No native generation,Android,model/pin/default changes or publication. Full corpus
is authorized for this mission; old nine-article restriction is superseded here.
Previous coverage experiments remain failed/not promoted. Owner manual-review
and consultation requirements remain binding. Handoff/worklog maintained each phase.

## Current checkpoint: coverage-v2 test COMPLETE, context gate FAILED (2026-10-29)

ADR-029approved repair implemented separately.1573host regressions pass;141actual
tokenizer/context runs over47questions(39seen+8new development) completed with0
native answers.78old focus/v1contexts and budgets reproduced exactly. Raw Recall@4
100%on35supported tiny-fixture questions; v2complete selected coverage14/19French
vs v1=17/19, and15/16repair vs v1=14/16. V2misses FX01/02/03/04,SFR01,SR03;
both scoped inputs repeatedly select the same source. All prompts fit budgets.
Repair action handling/fallback help selected cases but v2is NOT promoted.

Report: docs/COVERAGE_V2_RESULTS_2026-10-29.md. Evidence:
artifacts/improvements/coverage-context-v2-2026-10-29-0001/. No phone/model/default
changes. Stop here: no generation or further policy repair. Proposed cheaper
explicit-compound group allocation without part embeddings is documented but NOT
APPLIED; discuss with owner first. Every future actual answer requires manual
source review, with runtime contract outcome distinct from semantic judgment.

## Approved v2 experiment scope (completed)

Owner approved after clarification: preserve full question scope in part inputs,
avoid shared-action splitting and test bounded explicit-compound two-group fallback.
ADR-029 versions the change; v1 and old evidence remain reproducible. Freeze8new
developer questions before scores and use39earlier French/repair questions as
regressions. Fixed budgets, <=2extra embeddings,0native completions, no Android,
new models or publication. First contracts/regressions, then actual tokenizer gate.
Manual answer review and consultation before further policy repairs remain binding.

## Current checkpoint: bounded coverage context gate FAILED, 2026-10-29

ADR-028 experimental host code implemented;1559host tests pass. Actual117context
runs over39seen French/repair questions used pinned native tokenizer and ZERO
native completions; all117fit existing budgets. Recall@4 is100% on the small
supported fixtures; complete post-budget coverage remains incomplete: French
compound3/4(new) vs1/4(focus); repair2/3both, with a regression swap. FX04loses
the annual-leave subject during part scoring and selects143instead of232; RX04
misses the second procedure. RX02also over-splits a shared-object action although
source coverage happens to pass. These are selection/parser defects, not observed
generator hallucinations. No answer exists to accept/refuse or review in this run.

Report: docs/COVERAGE_CONTEXT_GATE_2026-10-29.md. Evidence:
artifacts/improvements/coverage-context-2026-10-29-0001/. Gate failed: STOP real
generation and phone/default promotion. Proposed context-preserving part inputs,
safer action splitting and a bounded explicit-multi-request fallback are described
but NOT APPLIED. Next: owner consultation on that repair before further changes.

## Approved milestone requirements, 2026-10-29

Implement ADR-028 in the existing improvement copy, preserving historical profiles
and evidence. Owner requires manual source review of EVERY generated answer before
experimental acceptance/rejection, Recall@4 plus other retrieval metrics, causal
diagnosis and discussion of any hallucination fix BEFORE applying it, and prior
consultation for further major architecture/default/model/budget changes.
Start with unit/contracts/integration and retrieval plus actual prompt budgeting;
zero native completions until the context gate passes. Existing generation policy
and limits stay frozen. No Android changes or current phone request. Broader
general-chat/history and final knowledge packs remain held. No new answer exists
yet to review; previous raw outputs and manual judgments remain immutable.

## Latest scoped assessment: retrieval/selection, 2026-10-28

Owner requested assessing retrieval beyond one-evidence law questions, including
repair. Completed57 actual host retrieval queries, ZERO generator/phone calls.
36 historical law rankings/scores reproduced. New compound French queries:
complete raw top3 coverage4/4, focused admission1/4; compound repair3/3 vs2/3.
The fixed0.025 UNCALI focus rule discards requested subtopics after retrieval
finds them. Earlier single-article/whole-guide successes do not qualify it as a
general retrieval fix.22 relevant existing contracts pass; product code unchanged.
Report: docs/RETRIEVAL_SCOPE_ASSESSMENT_2026-10-28.md.
Evidence: artifacts/improvements/retrieval-scope-2026-10-28-0002/.
First attempt0001 failed on sandbox temp permissions before querying; retained.
LFM2.5 remains provisional French baseline; no model/default promotion. Assessment
ends before final prompt token selection. Broader architecture/no-pack/history
work remains held. Next: discuss the documented coverage-preserving selection
and dependency-recovery proposal; no unrequested architecture implementation.

## Completed generation checkpoint:4096quality reassessment (2026-10-28)

ADR-027 completed12seen questions (French5supported+1negative,MSA5+1):10newhost
completions and2immutable exact-profile4096records reused. Actual retriever/selection
rerun for all12; source/message hashes exactly matched before inference. No live
owned native generation/test remains.1540host regressions pass;22focused contracts
passed before inference. Phone was not used by this reassessment and remains free.

Matched completion4/11->9/11; full4096cohort10/12finished. Clear correct complete
requested rules4/10supported(2French,2Arabic); strict whole-answer semantic adequacy
3/10(1French,2Arabic).3material errors,1ambiguous/conflicting,2unfinished among
supported. Both negatives identify missing limitation-period information; Arabic
negative adds a poor unasked factual summary. Four already-completed2048answers
remain byte-identical, including wrongNR02. FR01passes BOTH reference/quantity
contracts yet is materially wrong. This is a FAILEDpromotion gate, not a fix.

Report: `docs/LFM3_HIGH_BUDGET_QUALITY_RESULTS_2026-10-28.md`.
All exact Q/A/sources and machine records:
`artifacts/improvements/lfm3-quality-4096-2026-10-28-0001/`.
See ACTUAL_ANSWERS_AND_SOURCES.md,summary.json,assistant-source-review.json and
independent-review.csv. Source review is assistant-only, not independent legal gold.

No app/model/pin/sampling/corpus changes or further phone calls. Earlier phone-use
clarification remains: ONLY longNR14contended; original micros/confirmation untouched.
Next: report findings to owner; do not start another model/budget sweep, Android
promotion, final-pack work or held no-pack/history/architecture implementation.
All following subsections are historical checkpoints, not live-job instructions.

## Historical checkpoint: owner-requested4096quality reassessment

Owner now explicitly requested testing answer quality again with the larger budget.
ADR-027: host-only,12existing French/MSA questions (5supported+1negative each).
Reuse immutable exact-profile4096FR12/NR14records;10new completions maximum. Rerun
actual Granite/retrieval/admission/atomic selection for all12 and require exact
source/message identity BEFORE generation. Same model/runtime/sampler, natural
thinkingON,4096total/context6144, unchanged input/evidence limits. No Android,
download, corpus expansion, app change or automatic further budget/sampling sweep.
Artifacts: `artifacts/improvements/lfm3-quality-4096-2026-10-28-0001/`.
Next: validate harness, execute frozen diagnostic batch, review every final against
actual sources and compare completion/correctness/completeness/citations separately.
All prior experiments remain complete/immutable; phone released. Other architecture
and general-chat/history work remains held. This supersedes the prior stop-on-discussion
only for this explicitly authorized quality diagnostic.

## Historical checkpoint: initial LFM3/phone experiments complete

All requested scoped experiments finished; NO owned native generation/device test
remains running. Phone was released after the approved confirmation. All older
subsections below are retained historical checkpoints, NOT instructions to relaunch.

Final report: `docs/LFM3_COMPLETENESS_AND_PHONE_RESULTS_2026-10-28.md`.
Final manifest/profile: `artifacts/improvements/lfm3-gpu-phone-2026-10-28-0001/`
`FINAL_EXPERIMENT_SUMMARY.json` and `experimental-native-phone-profile.json`.
32LLM requests across4ledgers (including1lost/unscorable initial final and1failed
native budget probe); all retained. No LFM2controls or conditional6144host calls.

CPU4decode15.959and16.467tok/s; CPU8=8.164; fullGPU=13.990and10.548; partial12=7.995.
Vulkan plugin works: Xclipse920 and25/25layer placement confirmed. GPU improves
prefill; CPU4 is the observed long-decode candidate, not a global optimum. Warm
untouched confirmation2calls both completed within180s, thermal2before/after.
No utilization% or isolated hardware bottleneck claim. User confirmed ONLY the
long Arabic test had other phone use; initial short comparisons were untouched.

4096configured/actual output fits observed RAM (~2.15GiB processpeak). Final phone
NR14used4096tokens without reasoning close/final; wall387.19s is CONTENDED and must
not be used as an idle-phone benchmark or single-cause thermal claim. Host4096
finishes the two cases but Arabic source fidelity still fails. Official thinking
OFF reduces exhaustion yet introduces/retains material source errors. NO LFM3
promotion, no APK/default/pin change. Final native profile is research-only and
explicitly quality-gate-failed. Actual answers/source reviews and failure logs exist.

Validation:1532host regressions pass;2additional bounded-window contracts pass.
Next: discuss findings with owner. General-chat/history, broader architecture work,
final owner packs and publication remain held. Do not continue inference/tuning
from an earlier plan or treat experimental hardware access as product acceptance.

## Historical checkpoint: higher budgets and CPU/GPU phone performance

2026-10-28: original LFM3 experiment finished21attempts (19scorable, one lost final,
one failed budget probe). Default thinking exhausted7/11; official thinking-off
reached EOS8/8 but French2/2 still emitted reasoning closers and material source
errors remain. All actual finals/recovered finals/sources and source-based assistant
review are in `artifacts/improvements/lfm3-2026-10-28-0001/ACTUAL_ANSWERS_FOR_REVIEW.md`.
Three planned LFM2 controls were NOT RUN after quality failure; no promotion.

Owner then authorized higher thinking budgets and physical phone (ADR-025), then
effective CPU/GPU utilization (ADR-026). New budget outputs:
`artifacts/improvements/lfm3-budget-phone-2026-10-28-0001/`.
Host4096total output/context6144 finishes FR12(2538tokens,81.31s) and NR14(3136,85.89s).
FR12 requested core/consultation correct; NR14 still materially wrong (18years
misread as over20, incorrect1.5day rate). No6144-output tier needed: neither hit4096.

Samsung R3CT908DHHR online. Official LFM3 weights/runtime hashes verified on device.
Native CPU4threads FR12 finishes at2048cap in92.58s and4096cap in89.94s, both1323
emitted/1122reasoning. Same final contains unsupported weekly administrative/
negotiation claim: higher capacity did not fix it. Native only, not APK/full RAG.
Peak RSS about2.11/2.15GiB, minimum MemAvailable2.70/3.05GiB respectively.
Both ended Android thermal status3(severe); cooldown observed status1. No root,
driver, RAM Plus, governor, USB configuration or mobile-data changes.

Official CPU archive exposes no GPU backend. Isolated same-commit Vulkan plugin
initially failed dlopen on bad_function_call vtable. Shared-C++ repair compiled with
no-undefined linking, after a retained transient shader-compile failure and lower-
parallelism build retry. Device plugin/runtime hashes verified; plugin now detects
Vulkan0 Samsung Xclipse920 (reported8256MiB unified budget; not extra discrete RAM).
GPU artifacts: `artifacts/improvements/lfm3-gpu-phone-2026-10-28-0001/`.
Four short probes finished: CPU4=15.959tok/s, CPU8=8.164, GPUfull+CPU4=13.990,
GPUpartial12+CPU4=7.995. All256tokens, same real-retrieved FR12 prompt, context6144.
GPUfull improves prefill(103.14vs60.55tokens/s) but loses decode throughput; CPU4
is the measured long-answer candidate. These are single warm-phone probes, not a
claim of global optimality or100%utilization. Cooldown gates prevented two launches
before inference; those are not native-call retries. Main host regressions1532pass.
GPU loader-only verbose proof completed with ZEROquestions/completions: Vulkan0,
25/25layers assigned GPU, actual993.13MiB model buffer. No GPU utilization% measured.
The final CPU4 Arabic NR14/4096 phone validation is RUNNING; process/log in
`cpu4-full-NR14-0001`, exec session56914. Do not launch a duplicate or another
microbenchmark. This is the final allocated native generation in this experiment.
Owner clarified phone USE DURING THIS LONG NR14run: its latency/slowdown/thermal
attribution are CONFOUNDED. Earlier short CPU/GPU comparisons were untouched per
owner. Thermal3 is an observation, not an isolated inference cause. Owner explicitly
authorized a NEW announced~3minute untouched CPU4/GPU4 confirmation after the current
run finishes/cools. Exactly2short calls in separate confirmation-0001 ledger; no
long repeat, no reset of the original four-probe allocation. Do not announce/start
the window until prepared. Full report draft:
`docs/LFM3_COMPLETENESS_AND_PHONE_RESULTS_2026-10-28.md`.
Next: wait for final answer, review; cool, announce authorized window, confirm two
short configurations; finalize evidence/decision/state and report back.
Finish reports and preserve every failure/output. No phone driver/power changes.
App/product defaults unchanged;
general-chat/history and all other architecture implementation remain held.

## Historical checkpoint: initial LFM3 diagnostic — 2026-10-28

Official ~1.05GB LFM3 QAD-Q4_0 hash is verified; isolated b11960 loads it and
matches official-template rendering. Initial61 focused/1522 full regressions pass.
First FR01 completion was lost by an overly strict recorder echo guard: UNSCORABLE,
not a model failure. The subsequent zero-budget control FAILED; raw API ignores
generation_prompt needed to arm the old reasoning-cap mechanism. Preserve both
attempts and every log. Repaired recorder retains final-only captures before guards;
63 focused checks pass. Final protocol is in UNCAPPED_PROTOCOL.md, freeze-0003.

Natural thinking (no separate reasoning cap), total2048, input1024/context3072;
same runtime/sampler/messages and real retriever-selected evidence for both models.
FR01 excluded from BOTH scorable batches:11paired cases, French4supported/1negative,
MSA5supported/1negative. Total allocation24 includes lost attempt and failed probe.
LFM3 scorable batch is running before matched LFM2; do not launch duplicate native
jobs from this note. Check owned process/session and ledger. General-chat/history
and other architecture work remain held; app/product defaults unchanged.
Artifacts: `artifacts/improvements/lfm3-2026-10-28-0001/`.
Next: finish bounded LFM3 then controls, source-review all actual answers and report.

## Current improvement fork — 2026-10-27

**Latest verified checkpoint, 2026-10-28:** all **1,512 host regressions pass**
(`regression-0005.xml`). Five questions-only integrated French native calls finished:
one broad-context material failure, then four focused cases. Focused requested core
is correct4/4; strict whole-answer adequacy3/4. FR12's extra daily-authority clause
omits the consultation qualification; keep that defect open. FR14's correct partial
answer was rejected solely for a non-claim heading. Versioned plain French V2 fixes
that layout check and strengthens per-paragraph number/citation binding. Saved-final
replay accepts the unchanged FR14 text; it is not a new model result or a repair of
FR12's content. Older profiles and all original outcomes remain preserved.

Full report: `docs/FRENCH_INTEGRATED_RESULTS_2026-10-28.md`. Actual questions,
answers, selected canonical sources and independent review worksheet:
`artifacts/improvements/french-integrated-2026-10-27-0001/ACTUAL_ANSWERS_FOR_REVIEW.md`.
Model-only controls, fresh-answer quality, real conversation history/no-pack chat,
French Android capability and physical performance remain incomplete. No milestone
or product promotion from4seen cases; assistant review is not independent approval.
No native evaluation call or test from this milestone remains live. The five-call
native allocation is exhausted; do not repeat it from a stale log. No Qwen switch.

Current ADB backend is native LIBADBUSB, forced with ADB_LIBUSB=0 for that daemon.
Windows sees the Samsung/WinUSB interface; ADB reports `(no serial number) offline`.
A daemon-only comparison replaced the previous forced LIBUSB/empty list. No ADB
clients or phone tests were live; no driver/USB/mobile-data settings changed. This
blocks device acceptance, not independent host work. Transport observations are in
`artifacts/improvements/phone-transport-2026-10-28-0001/`.

**Latest owner steering:** French Moroccan Labour Code material has been collected;
stop forcing MSA. Primary next evaluation is French questions and French answers
against the owner's French source. MSA/Darija are not release requirements now.
Owner source supplied: `../Code_du_travail_Maroc_FR/articles`. Use only a small
development subset; the owner retains final-pack authoring. Do not guess an edition,
translate Arabic evidence and call it the owner's French corpus, or expand it all.
Historical MSA/French results remain immutable.
Earlier French LFM diagnostics found 6/8 fully adequate supported answers (8/8
requested core points), but used assistant translations and did not measure French
retrieval. They are development evidence, not a product quality pass.

F1 French fixture passed five preservation/transport tests. Nine original articles
are checksum/body-verified, with complete canonical bytes retained (including CRLF).
A first capture correctly rejected the LF/CRLF comparison mismatch; compare only
line endings against JSON while keeping original evidence bytes. Real Granite
maximum input 262 tokens, no clipping; local fixture 35,827 bytes, no native calls.
French retrieval on 18 frozen natural questions ranks every required article first
for all 12 supported questions. Current UNCALI admission rejects all twelve.
Evidence: `french-source-2026-10-27-0001/local-0002`,
`french-retrieval-2026-10-27-0001`. These tiny development results do not prove scale.

Owner explicitly rejected supplying context manually. Next (ADR-022): repair the
integrated development path, then submit questions only to PackRAG.answer. No direct
generator context-injection comparison was run. Implement/validate opt-in ranked
development admission and plain French grounded output before native testing.

ADR-022 implementation now passes the whole host regression gate: **1,498 tests**.
New development admission uses real retrieval order (up to three roots), keeps
declared parent/requires/annotation/conflict companions atomic, and rejects missing
required evidence. It needs explicit constructor opt-in; release/legacy defaults
are unchanged. Plain French profile removes generated output protocol/grammar,
retains citations/quantity/truncation checks, and opts into French word/unit parsing
without changing historical parser defaults. Numeric contracts still do not prove
that, for example, a leave cap is a deadline.

The first full regression had 1,497 passes and one new failure: an oversized generic
required group was reported as a legal conflict. Repaired only the new development
classification to INPUT_TOO_LONG, preserving atomic rejection; rerun passed all
1,498. Earlier focused sandbox run had 48 passes and nine temp-permission setup
errors; full unrestricted rerun covers those contracts. All failed logs retained.
Questions-only real LFM smoke launched in
`artifacts/improvements/french-integrated-2026-10-27-0001/smoke-0001`.
Do not launch a retry from a stale log or claim the semantic gate until its exact
result is inspected. ADB inventory is currently empty; no Android code/default was
changed by this host milestone.

**Historical checkpoint before the focused repeat:** broad ranked smoke finished and FAILED source
review despite `ANSWER_ACCEPTED`. It mixed annual leave into the maternity benefit.
Actual retrieval's first hit was correct. All three dependent pilot questions were
stopped; the owned native server closed. Record: `smoke-review-0001.json` plus exact
final, source text, selection, original gate flags, token partitions and timings.
Do not treat source-ID/quantity acceptance as semantic truth.

Versioned repair `development-focused-context-v2` filters uncalibrated roots by a
fixed 0.025 dense-score window, preserving already admitted/exact roots and all
required companions. No gold evidence or expected IDs enter runtime. Replay on the
same eighteen seen queries retains all twelve supported source requirements while
reducing positive scopes from36 articles to15. Out-of-topic admission remains four
of four; this is a focus repair, not absolute relevance calibration. Sixty-one
focused contracts passed. Whole regression rerun is in progress (`regression-0003`);
only after it passes is one integrated FR02 repair smoke allowed. The three other
cases then require individual source-review gates. No native job is currently live.

**Current goal:** improve answer quality, retrieval performance and actual phone
performance. I1 import is complete; I2/French integrated host improvements are
implemented and under native validation. General-chat/history, broader quality and
actual Android performance still remain; no overall completion is claimed.

**I2 in progress (ADR-017):** candidate-wise relevance and focused prompt scope are
implemented in the host and Kotlin development paths. Only relevant roots and
their declared conflict companions reach representation selection. Baseline
callables remain reproducible; the improved development app explicitly selects
`candidate-admission-v2`. New shared vectors and actual-format integrations are
under validation; no quality/performance promotion is claimed yet. Evidence:
`artifacts/improvements/i2-2026-10-27-0001/`.

I2 host gates now pass: 156 focused tests, 21 expanded admission/conflict cases,
then all 1,428 regression cases. Kotlin/JVM 103/103; offline APKs built. Actual
Granite/LFM host comparison used two calls: legacy English 459 prompt tokens/two
selected chunks; adding the unrelated Arabic pack caused the recorded rendering
failure with no generation; focused mixed-pack path selected only the relevant
chunk, 426 prompt tokens and a correct cited inspection instruction. Single-run
host walls about 12.002s versus 8.700s; these are not controlled speed estimates.

Two natural-question probes ranked the correct passage first but admitted nothing
because the synthetic packs are UNCALIBRATED. That is the next admission/authoring
bottleneck, not missing dense recall on these tiny probes. No threshold was silently
relaxed. Mixed-schema capability handling remains pending.

Phone parity is prepared but **not run**: connection dropped during APK installation.
Two retry observations reported device not found/empty device list, including after
the owner's reconnect reply. No current test is assumed running from a stale log.
Continue independent host quality work; actual-device speed remains unverified.

Independent LFM sampling pilot (ADR-018) completed four seen MSA calls. It did not
pass source-fidelity review; only the sector comparison was substantively adequate.
Exact outputs and limitations: `docs/SAMPLING_QUALITY_REVIEW_2026-10-27.md`.

The owner-approved Qwen3.5-2B Q4_K_M download is complete: 1,280,835,840 bytes with
the upstream SHA-256 verified. Twelve host comparisons (vendor direct four,
greedy direct four, bounded thinking two, complete-unit layout two) completed.
Greedy improves fluency, but repeated scope/quantity errors and invented missing
facts fail the gate. Thinking exhausted both total budgets; spacing alone failed.
Do not switch the app model or run the fresh evaluation. Twenty-one focused
layout/comparison contracts passed; these are not semantic acceptance. Full record:
`docs/GENERATOR_COMPARISON_REVIEW_2026-10-27.md` (ADRs 019/020).

No native model job remains running. Windows observes Samsung USB interfaces but
the unrestricted ADB inventory is still empty after native/libusb observations;
do not claim a stable device connection or launch instrumentation against a stale
handle. No driver reset, network isolation or mobile-data change was performed.

Completed before the French steering: 18 natural MSA retrieval-only probes on the
existing 9-article/11-chunk pack, no generation. All supported root/companion groups
occur within the first three fused hits. Existing validation admission precision
is 6/10 (60%), with one unsupported question admitted. A fit-only projected refit
reaches 5/6 (83.3%) validation precision, below the declared 90% target; do not
install it. This separates strong tiny-pack recall from weak admission/completeness.
Six metric contracts pass. French work must remeasure this on French data rather
than transfer Arabic thresholds. Evidence: `i2-natural-2026-10-27-0001/run-0001`.
The preceding product-only regression suite passed 1,388 cases; this count is a
different test selection from the earlier 1,428 whole-repository I2 gate.

Next gate: repair any contract failure, run actual host contamination/isolation
smokes and short Android parity, then measure natural-query retrieval and tackle
the generator's condition/qualifier failures. Import work alone is not the goal.

Working directory: `PackRAG-Improved-2026-10-27`; branch
`codex/developer-import-improvements`. Original `PackRAG-M4-GitHub` is preserved.
Copy verification compared 20,806 files with zero mismatches; a separate 598-file
source/document check also matched. Regenerable build/cache directories were omitted.

Completed milestone I1: easier developer import (ADR-016). Host unsigned opt-in,
preparation CLI, Android unsigned-manifest policy, persistent trust label and a
separate development application ID are implemented and I1 acceptance passed.
Signed-only defaults remain on the host API and release/demo Android policy.
Invalid present signatures do not fall back to unsigned mode. Archive, payload,
SQLite/index and compatibility validation remain required.

Host attempt 1: 16 passed, 12 setup errors from sandbox temporary-directory access.
Attempt 2: 27 passed, one test-helper failure: it tried to read importer audit
metadata from the deliberately reduced immutable evidence snapshot. Repair that
assertion at the importer boundary; do not weaken the evidence snapshot.
Attempt 3: all 28 focused host tests passed. Full host suite: 1,406 passed and one
sandbox hard-link permission failure; the affected distribution module passed all
17 tests outside the sandbox (including that failed case). Kotlin/JVM: 101 passed,
zero failures/errors/skips. Offline debug and instrumentation APK build passed.
The first Gradle attempt could not connect to its daemon inside the sandbox; the
same build succeeded outside it. Failed logs remain preserved.

Samsung `SM_S908B`: isolated `UnsignedDeveloperImportDeviceTest` passed in about
2.023 seconds. Actual Android import, database/index validation, overview, registry
reopen, deactivate/reactivate, unsigned trust persistence, signed-only rejection and
unknown-signer rejection passed. The original app was not replaced. No model calls,
UI picker navigation or new generator-quality claim. CLI example prepare/validate
also passed after setting a workspace TEMP path (initial sandbox attempt failed).

Final I1 smoke: one actual Granite + pinned LFM Windows-host call on a freshly
built unsigned synthetic pack passed. Question: "What must I do before inspecting
Cobalt-Q?" Answer: "1. Disconnect Cobalt-Q from power before inspection. [S1]".
EOS, no truncation; 152 generated tokens (135 reasoning, 17 final/terminal), about
11.532 seconds end-to-end after model setup. Exact question/evidence/settings/final
are in `native-smoke-0001/`; private reasoning is not saved. This verifies the
import-to-answer path, not general repair competence, MSA quality or phone latency.
Final summary: `artifacts/improvement-fork/2026-10-27-0001/validation-summary-final.json`.
The final packaged APK hashes match the APKs tested on the Samsung. Original
preservation check: 20,806 files, zero mismatches; original Git changes remain the
two pre-existing user document edits and the earlier architecture-audit artifacts.

Following I1: I2 admission/pack isolation; see the current entry above.
Architecture findings, limits and repair order: `docs/ARCHITECTURE_REVIEW_2026-10-27.md`.

Details: `docs/IMPROVEMENT_WORK.md`, ADR-016 and
`artifacts/improvement-fork/2026-10-27-0001/`.

## Preserved pre-fork history (not current execution instructions)

ENGLISH/FRENCH MEASUREMENT COMPLETE,25October2026:20new calls/56cumulative in
this answer-quality series,10per language. Same questions/source identities,
matched nonofficial development translations and native1024/2048settings.
English5/8fully adequate supported, French6/8; French requested core facts8/8,
but two source-binding issues prevent full adequacy. English has CDIshorter-
period and additive-rate errors plus an employer-agreement qualifier loss.
Both decline both unsupported financial facts but inventS1for empty-source
F09notice (normal app blocks that probe before generation). All20EOS, no final
truncation; F02thinking hit1024in both languages, other18ended naturally.
Full1,400tests passed; prior outputs/defaults/Android/user edits preserved.
No promotion, inference running, download or publication. Report:
docs/m5/ENGLISH_FRENCH_GENERATOR_RESULTS.md; exact20answers/source translations:
artifacts/answer-quality/enfr-language-0001. No more calls in this allocation.

ENGLISH/FRENCH MEASUREMENT AUTHORIZED,25October2026: owner requested both.
Run20new calls (10per language), same10questions/exact source identities as
MSA high-cap baseline, assistant-authored equivalent development translations.
Freeze and check qualifiers/quantities before generation. Reasoning1024,total2048,
context3072,input<=1024, unchanged GGUF/template/binary/greedy sampler. ADR015
records new20call allocation (prior36unchanged; cumulative maximum56), not a
retroactive change to previous experiment ceilings. No new Arabic calls,
production pack/retrieval/app changes, downloads, Android or publication.
Next: translation contracts, freeze20prompts, run one batch, source-review/audit.

Active batch: artifacts/answer-quality/enfr-language-0001. Seven translation/
identity contracts passed; all20prompts frozen before inference, <=1024prefill.
No new English/French retrieval is run: this tests generation from matched
translations of the same MSA-selected evidence. Source descriptors retain the
original Arabic chunk identity/hash and a separate translation hash. Do not edit
the frozen fixture/harness during generation. Record script-language Latin as
distinct from manually judged English/French compliance.

MSA-ONLY DIAGNOSIS COMPLETE,25October2026:20new calls/36combined,10frozen MSA
questions paired256/1024reasoning with fixed Arabic/plain prompts and actual
admitted evidence. All8supported required articles selected. Low10/10thinking
closures forced; high10/10natural (partitions413–907); no final truncation.
Strict assistant adequacy4/8supported at256,3/8at1024. Both refused F10money but
invented percentages/S1on empty-source F09probes (normal app correctly blocks
that case before generation). High F06misassigns44weekly to agriculture; high
F10reverses leave entitlement despite natural reasoning closure. Neither setting
qualifies. Final1,393tests passed; all prior outputs/defaults/Android/user edits
preserved. No production promotion, inference running, download or publication.
Read docs/m5/MSA_REASONING_BUDGET_RESULTS.md and exact20answers in
artifacts/answer-quality/msa-budget-0002. No more calls in this authorized batch.

MSA-ONLY REASONING DIAGNOSTIC AUTHORIZED,25October2026: owner said proceed after
MSA scope clarification. Run10existing frozen MSA questions, paired256/1024
reasoning, common Arabic/plain instructions and frozen actual admitted evidence.
Maximum20new calls/36combined; no sampler/model/default/Android changes. ADR014
uses2048total in both cells and actual prefill<=1024within pinned3072context,
leaving>=1020final-token headroom at the high cap. Current retrieval/admission
is measured before generation; empty-source calls are explicitly abstention
probes, not the normal product path. Freeze all prompts before outputs, then
complete the batch and source-review correctness/completeness/support separately.
Next: contract tests, freeze10case evidence, run20calls, review and report.

Active native run: artifacts/answer-quality/msa-budget-0002 (0001is preparation
only,0generation). Eight harness contracts passed. Exact prepared prompts were
derived unchanged into0002after optimizing historical-preservation scans:
full snapshot/end verification, critical input/code/config checks per case.
Sources cover all8supported cases; F09is an explicit empty-evidence probe.
Frozen balanced paired order and settings remain unchanged during the batch.
Do not edit scripts/answer_quality_msa.py or protected inputs while it runs.

OWNER SCOPE CLARIFICATION,25October2026: required capstone language is MSA input
and MSA output. Darija is too ambitious and is NOT a required capability or
release gate. Preserve historical Darija questions/results as exploratory data;
do not rewrite them or use the mixed pilot's aggregate as an MSA-only score.
The latest four-case set contained3Darija questions and1MSAquestion (P07), which
answered the main seniority/pay distinction but still changed qualifications.
Earlier MSA P02also recovered core figures with scope/summary issues. Reliable
MSA-only performance remains unestablished;10frozen MSA development questions
are unexecuted. Verify required-language performance with adequate reasoning
before choosing another generator or redesigning the product for Darija.
This clarification authorizes no new model calls or production changes by itself.

PLAIN-INTERFACE FOLLOW-UP COMPLETE,25October2026: exactly4authorized new calls,
16combined with the prior12. Same questions/full canonical passages, same native
pins/sampling/budgets. No selector/Q/U/B/JSONgrammar. All4completed, no truncation.
3Arabic outputs; main content/partial-answer handling improved in3cases, but
P04still reverses the favourable maternity exception and answers in English.
P06drops a statutory exception; P07changes enterprise/job and≤18/<18wording.
No fully clean source-faithful output; no automatic product acceptance/promotion.
Final1,385tests passed. Prior artifacts/product/Android/owner edit unchanged.
Report: docs/m5/PLAIN_INTERFACE_DIAGNOSTIC_RESULTS.md; exact outputs/reviews in
artifacts/answer-quality/plain-interface-0001. Original pilot hold and10fresh
questions remain unchanged. No inference running. Next report/discuss these
remaining generator/prompt/configuration failures before additional calls.

ANSWER-QUALITY PILOT FINISHED/FAILED,25October2026, `codex/answer-quality-small-pack`.
Q1/Q2implemented and software green: final1,380passed,0failures/errors/skips.
Q3native pilot:4seen cases for each candidate,12actual completion requests of
maximum38. Adequate accepted explanations: A0/4, B1/4, assistant source review.
Original B3contract accepts included1question echo and1citation-support failure;
exact-echo contract repair rejected the saved echo on replay with0new calls.
Both candidates held. Q4ten frozen DEVELOPMENT questions,2repair scenarios and
2scope-matched model-only controls are intentionally unexecuted. No inference is
running. No promotion/Android/publication. Signed41-unit fixture `inputs-0003`
retains exact original DB/dense bytes; all16,440protected files/owner edit match.
Report: docs/m5/ANSWER_QUALITY_RESULTS.md. Exact answers/source reviews and blank
8-row independent sheet: artifacts/answer-quality/review-0001. Remaining defects:
language compliance, question echoes, semantic evidence selection, per-claim
source support and unsupported-part handling. These are not fixed by valid JSON.
Stop before dependent testing or another architecture/model proposal; report the
failed pilot to the owner first. The ledger is native-calls.jsonl in that root.
Owner authorized structured single-call versus bounded two-call comparison;
Arabic/Darija→MSA, existing9articles only, no scaling/download/Android/publication.
ADR013 defines exact budgets and gates. Baseline source still matches1343passed
tests. Next: signed annotation/JSON contracts and adjacent integrated path, then
four seen-case pilot; do not run fresh questions after a materially wrong accept.
Preserve the owner edit and all historical data/profiles. Current task supersedes
the previous next-action text below, without changing its recorded outcomes.

BOUNDED PRODUCT CHECK FINISHED, 25 October2026: no running model/test process.
Final full suite:1,343 passed,0failures/errors/skips. Eight DEVELOPMENT questions
on the existing nine articles:14records/13actual batch generations. All seven
supported questions selected required article IDs; unsupportedP08never invoked
the model. Original grounded states:2accepted/3quotes-only/1rejected/1unusable/
1no-relevant. After exact68-file source preservation, bounded Arabic accusative/
noun-measure and GAP-language repairs revalidated8saved finals with ZERO new
generations:4accepted/2quotes-only/1unusable/1no-relevant. These are contract
states, not accuracy. P04scope/cancellation wording andP06opening/clutter still
need revision; P01/P03spurious gaps andP07cap exhaustion prevent reliable expert
delivery. Product usefulness gate NOT ACCEPTED; do not advance/promote on tests.
All15,046 protected files and the owner edit are unchanged;14human-review rows
remain blank. Report: docs/m5/M5B_RESULTS.md; final audit:
artifacts/m5b/small-product-review-0001/FINAL_AUDIT.json. Model-only comparisons
are qualitative and confounded by unmatched country/context metadata.
Next: owner/source review of these actual answers and an answer-quality revision
before any corpus expansion. M5croles/two-call design and ADR009chat remain
unimplemented; Android/default/publication unchanged. Original phases below
are retained history, subordinate to the owner scope correction.

OWNER SCOPE CORRECTION,25October2026: stop scaling/collecting articles; prove
the product on the existing nine-article test pack. Corpus extraction/rendering
already completed589articles/156pages after two retained discrepancy failures;
visual acceptance, variant builds and indexing have NOT occurred. No collection
process was still running at that scope correction. Variant/workbench scripts are unexecuted
WIP and must not be launched under the corrected scope. Current known-good gate:
phase2 natural-question signed-pack/Granite/admission/LFM answer passed;1,292
software tests passed. Next: bounded versioned output-contract repairs and a
small fresh real-answer evaluation with semantic review before any expansion.

M5b active, 25 October 2026, branch `m5b-labour-retrieval`. Owner authorized
the reviewed mission and amendments. Phase0 baseline: restricted attempt0001
failed Windows temp fixture access (300 failures/208 errors); unchanged normal-
access attempt0002 passed all1,137 tests in48.65s. Design/acceptance sequence is
docs/m5/M5B_DESIGN_NOTE.md and ADR-011. Protection capture preserves historical
files, M4/Android/default pins and an exact pre-edit pilot source capsule.
Phase1 passed: deterministic Arabic search/reference helpers, separate bounded
quantity parser, portable JSON vectors, FTS adjacency and archived-source tamper
contracts. Full regression0003:1,282 passed/0failed in64.40s; all15,046 protected
files unchanged. Prior0002 correctly detected that historical pilot source
guards cannot assert identity with a changed runtime; archival tests now verify
the exact51-file pre-edit capsule while new execution remains strict. No old
manifest/output was rewritten. First language test expectation failure retained.
Phase2 passed: schema1.2 opt-in signed Arabic retrieval/development calibration,
instrument scopes and ambiguity, actual normalization integrity, shared old
conflict/cap behavior and new admitted-only generation pool. Final regression
admission-regression0003:1,292 passed/0failed. Actual admission-walk0003 accepted
the natural minimum-age question with the correct fifteen-completed-years fact
and onlyS1. Raw final/evidence/token/source identities are retained. Small fit
precision1.0 but validation2/3 is development evidence, not release calibration.
Failed startup0001 and numeric-fallback/overbroad-pool0002 remain retained.
Next: phase3 full-source extraction/discrepancy and visual verification before
pack expansion. Language helpers and admission checks are not legal correctness.
No Android/device/publication/default promotion or M5c roles work authorized.

25 October 2026: real Arabic Moroccan Labour Code host pilot completed.
Nine official articles from the 9 February 2021 Adala consolidation, 11 chunks,
16 frozen fresh questions: 39 primary records / 25 actual generations plus
10 separately planned supplied-reference diagnostic generations. Full Python
regression: 1,137 passed, zero failures/errors/skips. No runtime/profile/model
change, Android work, default promotion or public push occurred. Six questions
were blocked before generation; five had supporting source articles but failed
the uncalibrated exact-alias admission policy. Supplied-reference answers are
diagnostics, not successful production admission. Accepted outputs still contain
an incorrect Arabic-word quantity/contradiction and incomplete legal coverage;
correct facts can also be rejected by numeric/reference contracts. This is not
legal readiness, current-2026-law verification or independent human approval.
Report: docs/m5/LABOUR_CODE_PILOT_RESULTS.md; final audit:
artifacts/m5/labour-article-review-0001/FINAL_AUDIT.json. Historical evidence and
the owner's existing M5A_RESULTS.md edit are preserved. Next action: agree the
next runtime revision using both repair and legal evidence; select-then-explain
and unit roles remain proposals, not implemented. Final owner packs remain
excluded and Android remains deferred.

Current development branch: `m5a-grounded-answer`, host-first at owner request.
New profile/validator, explicit schema 1.1 canonical Arabic compatibility,
conservative admitted-parent evidence and supported host reasoning controls are
implemented experimentally. Host execution is finished: final regression 1,133
passed, zero failures/errors/skips; 94 frozen model records; 54 saved grounded
finals revalidated with 0 state changes and 4 source-binding extensions; one actual
post-audit runtime smoke passed. Main comparison: GROUNDED 18/40 structural accepts,
9 quotes-only, 10 abstentions, 1 rejection and 2 unusable; QUOTES 26/40 accepts,
11 abstentions and 3 rejections. These are not semantic accuracy scores. A changed
procedural sequence was observed even in an accepted answer; do not promote.
Results: docs/m5/M5A_RESULTS.md. Human review of 221 rows remains blank/pending.
Android source/build/parity/UI/device work is deferred. The M4
QUOTES product/default and historical evidence remain unchanged. Nothing from
this feature branch has been pushed or released. General-chat/routing and full
M5–M8 acceptance remain separate pending work. Next action: review semantic and
usefulness failures before deciding the next explanation revision/Android port.

## 24 October: distribution/setup repair

The cumulative M0–M4 app behavior is retained. New setup changes add the exact
llama.cpp submodule, official checksum-pinned Gradle wrapper, standard-library
model/tool acquisition, portable SDK/JDK configuration/build launcher and ADB
override support. The development release supplies the original tested M4 APK,
approved signed repair fixture, small setup ZIP and exact Linux host runtime.
Models remain verified external downloads; private signing custody stays private.

Validation:1071 Python tests passed (the1054 baseline plus17bootstrap tests);
portable wrapper build passed99Android host tests and assembled APKs. Real small
download/ADB extraction/model hash checks and original APK signature passed.
The new compilation's native bytes differ, so the release retains original
tested build0120 rather than claiming fresh physical acceptance. See
docs/publication/DISTRIBUTION_VERIFICATION.json and docs/GETTING_STARTED_M4.md.
The immutable m4-baseline tag retains the initial source publication.

Publication baseline prepared23October2026 from the verified cumulative
checkpoint8f0ccaa5cfac125c2ec2adf291cef3d1d7d4c3b0. This includes the whole
project implementation achieved through M0–M4, not only the M4 diff.

M0–M4 functional gates: accepted within their recorded development scope.
M5–M8/final release acceptance: pending. General chat without a pack and
pack-agnostic policy revision: future work, not implemented in this baseline.

Current source: product/android and product/packrag. Retained earlier components
and evidence remain in their original relative paths for reproducibility.
The original checkpoint STATUS is preserved under
docs/publication/original-checkpoint-docs/STATUS.md. See README.md and
docs/publication/README.md for the publication boundaries and verification.

Fresh publication-copy Python regression:1054 passed,0failures/errors/skips.
All640 recorded Android build inputs,176 Kotlin and3 Java files match the
accepted source hashes. No new Android build, phone or emulator acceptance is
claimed. Post-M4 working-tree code/experiments are outside this snapshot.

## M5a host-first work in progress
24 October: owner authorized host work first. Phase0 tracing complete; branch m5a-grounded-answer, ADR-010 experimental contract written. H1 profile/validator/adjacent integration next. No new model results or Android acceptance yet. ADR-009 imported unchanged from the owner's earlier requirements; implementation remains pending.

M5a H1/H2 passed:65 targeted and1102 full Python tests; actual English signed-pack walking-0002 accepted. walking-0001 failure preserved. Next H3: explicit schema1.1 Arabic compatibility and conservative parent evidence. Android remains deferred.

M5a H3 passed73 targeted tests and actual signed Arabic host smoke. New-profile/evaluation-integrity subset57 passed. Zero-budget host control verified (1 closing token); original unsuccessful request preserved. Preparing final frozen40-case paired evaluation,6 actual runtime checks and4-case reasoning-mode comparison. Android and human semantic review remain pending.

Closure audit found bounded numeric-sign/percentage/currency token and blank-parent issues, plus quote-source export coverage. Regression expectations are prepared in test_grounded_post_audit.py; these are deliberately pending the repair after the already-running frozen model batch finishes. The earlier1120-pass result applies to its recorded test/source scope, not these new expectations. Original model inputs remain unchanged.

Assistant semantic review completed at the owner's request: all 80 primary outputs and 14 controls/runtime outputs reviewed against supplied evidence. Of 18 automatic GROUNDED accepts, assistant judgement: 5 adequate, 6 core-correct with issues, 7 materially flawed/condition-problematic. This is not independent human approval or a benchmark accuracy score. Correct-but-blocked applications, unnecessary partial-question refusals and quoted-output relevance/context failures are documented. See docs/m5/ASSISTANT_SEMANTIC_REVIEW.md and artifacts/m5/assistant-semantic-review-0001/. Original evidence and blank human CSV unchanged; no inference/runtime/Android change. User edit to M5A_RESULTS.md preserved separately.

Actual Labour Code host pilot started at owner request: official Ministry of Justice Adala consolidation dated9February2021, PDF SHA853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af. Nine articles/11chunks and16questions frozen under artifacts/m5/labour-code-articles-0001;4fixture/provenance checks passed. Four model-only controls and3integrated checks prepared. No inference result claimed yet. Current profiles unchanged; two-stage/role proposal still unimplemented; independent human/legal review and Android pending. Existing owner edit to M5A_RESULTS.md untouched.

## 2026-11-03 coverage selection checkpoint

The host-only coverage v3 experiment failed the answer quality gate. The focused coverage and runtime contract suite passed 51 tests. Compare the exact answers, sources and stage metrics in artifacts/labour-pack/host-coverage-2026-11-03-0001/RESULTS.md.

## Direct top-four host test

Bypassing admission and selection in a host diagnostic improved complete prompt coverage from 33/58 to 43/58 and from 0/8 to 4/8 on multi-article questions. Nine of 62 prompts exceeded the existing token budget. The four native runs produced two quote fallbacks and two abstentions. See artifacts/labour-pack/host-top4-2026-11-03-0001/RESULTS.md.

## 2026-11-03 LFM2.5 phone budget

The standalone CPU benchmark reached the 3,072-token slot boundary in 105.3 seconds. The server flagged truncation and Android thermal status reached 2. Higher tiers remain unmeasured. See artifacts/improvements/lfm25-phone-budget-2026-11-03-0001/RESULTS.md.

The follow-up standalone benchmark completed the 6,144 configured context tier without truncation. It processed 6,000 input tokens and emitted 128 in 299.844 seconds. Android thermal status reached 3, ending the ladder before 8,192. See artifacts/improvements/lfm25-phone-budget-2026-11-03-0002/RESULTS.md.

The standalone Samsung benchmark processed 10,000 total tokens without truncation in 719.718 seconds. Decode ran at 5.866 tokens per second and Android thermal status reached 3. See artifacts/improvements/lfm25-phone-budget-2026-11-03-0003/RESULTS.md.

The host output-cap experiment held prompt tokens fixed within five pairs. Raising the cap from 1,536 to 4,096 left all four French answers identical. P07 changed from truncated reasoning to abstention after 3,470 tokens and still did not answer the supported portion. See artifacts/labour-pack/host-output-budget-2026-11-03-0001/RESULTS.md.

The combined host experiment compared four and six automatic retrieval chunks against reasoning caps of 256, 512 and 1,024 on two French questions. All twelve calls fit the 1,536 total output cap. Six chunks recovered Article 52 on dismissal. No output passed both manual and automatic review. See artifacts/labour-pack/host-joint-budget-2026-11-03-0002/RESULTS.md.

The 24-question French host budget benchmark completed 36 calls with manual review for every output. On 12 paired hard cases the wider bundle improved article coverage from 7 to 9 and raised median inference from 39.9 to 52.7 seconds. Neither bundle produced a clean answer on these hard cases. All calls stopped below 1,536 generated tokens. See artifacts/labour-pack/host-budget-benchmark-2026-11-03-0002/RESULTS.md.

The instruction and reasoning experiment compared the current and shorter instructions at reasoning caps of 512 and 1,024 on two seen cases with fixed complete evidence. Shorter wording improved the dismissal draft, but both caps missed a required quote. Overtime drafts still mixed up rates. No condition passed both manual and automatic review. See artifacts/labour-pack/host-instruction-budget-2026-11-03-0001/RESULTS.md.

The user-language prompt smoke tested two matched French cases, one new French partial case and one new English case. Three responses fell back to quotes. The English case abstained despite Article 52 being present. No response passed both reviews. See artifacts/labour-pack/host-user-language-prompt-2026-11-04-0001/RESULTS.md.

LFM3 completed four matched user-language probes with a host-enforced 512-token reasoning boundary. It returned one quote fallback and three abstentions. Manual review found no gain over LFM2.5. The result compares the two tested model and runtime configurations. See artifacts/labour-pack/host-lfm3-user-language-2026-11-04-0004/RESULTS.md.

The reasoning headroom experiment replayed four fixed prompts at 1,024 and then without a separate reasoning cap. Natural reasoning closed after 1,056 to 2,046 tokens inclusive of the closing token. None passed both source review and automatic validation. See artifacts/labour-pack/host-reasoning-headroom-2026-11-04-0001/RESULTS.md.

The Labour Code guide host experiment compared six question pairs using identical retrieved evidence within each pair. Four baselines were reused and eight calls were new. The guide corrected one overtime band while introducing date and fact-handling errors. All six guided drafts fell back to quotes. See artifacts/labour-pack/host-labour-guide-2026-11-04-0001/RESULTS.md.

Prepared the GPU model comparison for owner review before downloads and inference. The frozen set has 80 questions. The proposed arms are Qwen3.5-2B, Gemma 4 E2B, Ministral 3 3B Reasoning, LFM3-1.7B and the LFM2.5 reference, with 400 paired main-run generations. See artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-prep-0001/PROPOSAL.md.

The owner authorized the Gemma download and narrowed execution to Gemma plus the three local checkpoints. The official 3.35 GB GGUF hash passed. All four models passed RTX 4090 layer-offload and positive reasoning-cap probes using llama.cpp b11960 Vulkan. The 80 automatic retrieval results and the matched budget plan are frozen. Article-level Recall@4 is about 86% on 73 supported or partial cases. The planned evidence contains every labeled article on 61 of those 73. The 320-answer scored run started with Gemma. Source review and a model decision follow the generation stage. See artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-0001/PROTOCOL.md.

Gemma completed 80 of 80 GPU generations with normal stops and 6.09 seconds median host latency. Source review of all 18 fresh Gemma cases found both retrieval misses and generation errors with complete evidence. See INITIAL_SOURCE_REVIEW.md and RETRIEVAL_REVIEW.md in the run folder. The scheduled Qwen, LFM3 and LFM2.5 arms share the same frozen evidence and run sequentially on the same GPU. Inspect scored-0001/*/answers.jsonl for durable per-answer progress and regenerate mechanical-summary.json using progress_report.py.

The four-model GPU generation run completed all 320 answers, verified all four 80-case memberships and exact native prompt counts, and stayed within the 6,000-token budget. Highest observed total was 5,984 tokens. The diagnostic review covers the 18 fresh cases per arm and selected older examples. All four models made material errors with complete evidence. No candidate was promoted. The report, raw outputs, exact evidence and blinded review export are at artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-0001/RESULTS.md. Full-set blinded quality scoring and phone measurements remain open.

The requested substantive review scored all 320 recorded answers. Gemma scored 58/80, Qwen 49/80, LFM2.5 47/80 and LFM3 44/80. LFM2.5 led the fresh subset at 10/18. This was an unblinded manual review that disregarded presentation defects and recorded missing retrieval evidence separately. SUBSTANTIVE_REVIEW.md and the 320-row export in the same run folder contain the judgments.

Retrieval root-cause replay reproduced all 80 frozen candidate lists. Among the 12 incomplete prompts, five questions lost an article before fusion, four at the fused cutoff and three at the six-chunk selection cutoff. The compatibility pack contains zero relation records. An additional Article 105 sibling-span omission was found. Full diagnostics and offline contrasts are in artifacts/labour-pack/retrieval-root-cause-2026-11-04-0001/RESULTS.md.

Cross-domain retrieval research and the 117-question host replay are complete. A wider branch pool recovered additional candidates but did not reliably improve top-six evidence. Lexical novelty recovered one software passage and lost a required Labour Code passage. The two-guide repair fixture is a ceiling check. No variant met the cross-domain promotion gate. The baseline replay matched the real retriever on all cases and the saved ranking on all 80 Labour Code cases. Forty relevant contracts passed. The report and versioned evidence are in `artifacts/improvements/cross-domain-retrieval-2026-11-04-0001/RESULTS.md`. The next decision depends on exact support surviving the real prompt budget on richer cross-domain cases.

The owner-approved query wording comparison ran 27 frozen host questions through three arms and the actual native prompt budget. Complete evidence improved from 16/21 to 18/21 with terminology expansion. The model arm remained 16/21, with one gain and one loss. All six unsupported controls received context in every arm. Manual review includes wrong-device evidence and rewriter language and constraint drift. Thirty-six relevant existing tests passed. See `artifacts/improvements/query-rewrite-2026-11-04-0001/RESULTS.md`. Advance curated hints to independent evaluation only. The runtime defaults are unchanged.

The 142-question cross-domain multi-evidence host benchmark is complete. Recall@4 averaged 88.04% over 124 supported and partial cases. The real shortlist was complete for 114, and the four-chunk ranking diagnostic packed complete support on 100, including 25 of 41 multi-evidence cases. The offline oracle packed all 14 downstream misses within the same caps. Normal focused admission admitted 11 complete prompts and two unsupported controls across four uncalibrated packs. The shortlist-only coverage pilot gained two synthetic repair cases and lost one law case. Both arms included wrong-model evidence in 16 of 21 supported synthetic repair questions. Keep the baseline. Eighty-six targeted contracts passed. The scored run and case audit are in `artifacts/improvements/multipart-retrieval-benchmark-2026-11-04-0001/`. Next decision is scoped applicability and verified companion-link evaluation before generation or Android work.

The research and bounded probes are complete. Exact device scope applied before ranking increased complete synthetic repair prompts from 15/21 to 20/21 and removed wrong-device evidence from 16/21 to 0/21. Scope did not resolve three unsupported facts about known devices. Eager mandatory links regressed one cartridge lookup. A conditional Article 37, 38 and 62 bundle completed both seen compound law prompts at the same budget, while a link to Article 62 alone left both incomplete. Sixty-eight existing contracts passed and neither probe generated answers. See `artifacts/improvements/evidence-contract-research-2026-11-04-0001/RESEARCH.md`. Independent source and answer review remain necessary before promotion.

CORRECTION, 5 November 2026. The previous 142-question prompt benchmark and companion research used the older four-chunk profile. The agreed current host baseline is SIX chunks, 2,400 prefill and 6,000 total context. The corrected replay reproduced all 80 latest Labour Code selected IDs, native counts and prompt hashes and replayed all 142 questions with unchanged shortlists. Complete support is 107/124 overall and 31/41 on multi-evidence cases, with macro Recall@6 90.59%. A controlled four-chunk arm at the same prefill reaches 102/124. The selector pilot is 108/124 with one synthetic repair gain and no losses. Six-chunk synthetic scope filtering reaches 21/21, with wrong-device evidence falling from 19/21 to zero. Older absolute scores and oracle or companion findings retain their four-chunk scope. Evidence and adapter-attempt history are in `artifacts/improvements/six-chunk-baseline-correction-2026-11-05-0001/RESULTS.md`. Use six as the baseline going forward.

Cross-language retrieval research is complete in `artifacts/improvements/cross-language-retrieval-research-2026-11-05-0001/RESEARCH.md`. A saved-rank ablation over 80 law cases has only five supported English queries over French evidence. Dense and hybrid both complete 3/5 at six physical hits, versus BM25's 2/5. Hybrid completes 3/5 at four versus dense's 2/5. Known missing evidence is dense rank 27 and 34, so disabling BM25 cannot recover it under the 24-candidate dense cap. Proposed language routing preserves exact identifiers and compares target-language lexical hints or translation. Admission's dense-rank-1 fallback must also be evaluated before any dense-only promotion. Six-chunk prompt budget remains binding. No generation or production routing change was made.

The owner requested a cumulative GitHub source update before more retrieval work.
The 5 November publication checkpoint includes the current Android, Python and
builder implementation with documented evidence through the language study.
All 182 current Android Kotlin files and three Java helpers are included. The
exported current source passed all 1,646 host tests with Python UTF-8 mode and
the filesystem access required by the installer test. Source identities and the
original environment-failure log are retained in
`docs/publication/checkpoint-2026-11-05/`. The checkpoint guide describes current
features and experimental limits. No new Android build or phone acceptance was
performed for this source publication.

Android synchronization is now in progress under ADR-031 at the owner's request.
Target is six chunks, 2400 rendered prompt tokens and 6144 total context, with
the ranked host path and source-language schema 1.1 compatibility. Native budgeting,
contracts, build, parity/runtime checks and the complete Android ZIP remain.

5 November Android build update: the port is implemented and build 0004 passes
109 Android JVM tests, 1646 existing host tests and 20 targeted distribution tests
(the latter rerun 17 existing tests plus three new archive checks). Both ARM64 and
x86-64 APK libraries match their refreshed identity pins. The embedded profile is
ranked-six-6144-v1, six chunks / 2400 prompt / 6144 context. French schema 1.1
canonical rendering and explicit warned development-ranked context are implemented.
All 691 build-recorded source/config inputs match the delivered build.

Android runtime acceptance remains pending. The owner confirmed the phone is
unavailable. The existing software emulator stayed ADB-offline with suspended VM
threads; no instrumentation test started. The prepared 142-case real SQLite/native
tokenizer parity test and small native-generation smoke have not passed or failed
on-device: they are UNRUN. No Android generation-quality or performance score is
claimed. See docs/ANDROID_UPDATED_6144.md and the versioned
artifacts/improvements/android-sync-6144-2026-11-05-0001 records. Packaging includes
the complete current Android source, pinned native source, APKs, shared source,
journey documentation and exact hashes; weights and installed toolchains remain out.
