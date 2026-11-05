# LFM3 completeness, thinking mode, larger budgets and physical phone

Date: 2026-10-28. Development experiments; no model or application promotion.
All requested exploratory experiments and the separately authorized untouched
CPU/GPU confirmation are complete. All owned native processes finished.

## What was tested

The owner requested LFM3 first for completeness and Arabic, then explicitly asked
for thinking OFF, larger thinking budgets, physical-phone capacity and effective
CPU/GPU performance. These are successive, separately recorded experiments. No
general-chat/history implementation, final knowledge-pack authoring, corpus
expansion or publication was resumed. The application still uses its existing pin.

Official model: LiquidAI/LFM3-1.7B-GGUF, QAD-Q4_0,1,049,615,680bytes.
Revision:b3f2ae5d73cd3c91bf40e8ba752c648aa05dffdf.
SHA256:43a7d09a0e9cba91b63eb7052488b9564569bddfd65754d2e426465e572a7452.
Official base/template revision:40ebe0aa6662c9d40389c2f5d565b6a2c6aebacd;
template SHA256:f45005c50cd2a97329722bf3a2dee9f16c04cdf825a589b280fb7e99e6827818.
Separate llama.cpp b11960 commit8642541b255bfb5dc39cd351a178be09013a55d6.
The old project runtime and model pins were preserved. Exact model, runtime,
dependency and command hashes are in the manifests identified below.

The host is an i9-14900HX,32logical processors,~31.7GiB physical memory. Host
inference used8CPU threads and zero GPU layers. The phone is the actual Samsung
SM-S908B, serialR3CT908DHHR, arm64-v8a, about10.27GiB OS-visible MemTotal. Native
phone inference initially used4CPU threads. Host and phone executables/architecture
and floating-point kernels differ: even seed0 is not a cross-device parity promise.

## Evidence came from retrieval

French cases use the nine complete original owner-supplied articles; Arabic cases
use the existing nine-article Arabic development fixture. Granite encoding,
actual retrieval, explicit experimental focused admission and existing atomic
selection produced the sources BEFORE generation. Gold article IDs or selected
passages were not given to retrieval. Those actual selected source bundles and
system/user messages were then frozen and replayed to isolate generator behavior.
No canonical evidence was clipped, translated or rewritten for this comparison.

This is a retrieval-to-generation research harness, not full PackRAG.answer/API
acceptance, and the phone phase runs a native server, not the APK. Frozen transport
selection reuses PLAIN_FR_V2 with an explicitly localized Arabic research system;
that override is not an implemented product Arabic profile. Real retrieval still
admitted unrelated article231 into the agricultural Arabic question. The correct
article184 was also present: the ensuing wrong6month answer was not caused by
absence of the required2496hour evidence. Focus/admission remain improvement areas.

The French and Arabic snapshots have different article231 age wording: French
STRICT under18, historical Arabic inclusive18. Every answer was judged against
its actual supplied text. This is not a certification of current Moroccan law.
Questions are seen developer material, not independently labeled or held out.

## Reproducible settings and the native API failure

Common sampling: temperature0.1, top_k50, repeat_penalty1.1, repeat_last_n64,
top_p1, min_p0, presence/frequency penalties0, seed0, samplers penalties/top_k/
temperature. No generated grammar, recursive retry, selector or model judge.
Every prompt is checked against the official Jinja render and actual native
tokenizer. Actual settings echoes, emitted-token counts, natural closing-token
positions, EOS and input/output truncation are retained. Private reasoning text
is discarded; final-only captures are kept before downstream guards can fail.

Initial native plan attempted the old1024 reasoning-budget mechanism. The first
FR01 completion returned, but the recorder rejected an absent response-echo field
BEFORE saving the final. That preventable harness failure makes FR01 UNSCORABLE;
no output or metadata is reconstructed. It was not regenerated or called a model
failure. Its native request/error/source capsule remain preserved.

Pinned source inspection showed b11960 does not serialize budget fields. A
one-token/zero-budget control then FAILED, and its echo showed generation_prompt
empty despite the request. server-schema.cpp lacks that field handler while
sampling.cpp uses the prefix to arm the budget sampler. The experiment therefore
explicitly switched to NATURAL THINKING with a hard combined output limit, rather
than claiming the requested reasoning cap had been applied. Native/parser sources,
failed probe and both protocol amendments are retained. This was decided before
the first scorable quality answer; no semantic result drove that API repair.

## Thinking ON versus official thinking OFF

Thinking ON used2048TOTAL generated tokens,1024maximum input and3072context.
Thinking OFF used the UNEDITED official enable_thinking=False template and server
--reasoning off. Exact official/server parity confirmed the resulting closed
assistant prefix. Same source/system/user bytes, model, sampler and limits.

| Shared questions | Thinking ON: native EOS | Thinking OFF: native EOS | Mean host wall ON/OFF |
|---|---:|---:|---:|
| French FR12/FR14 |0/2|2/2|50.55s /16.34s|
| Arabic six questions |3/6|6/6|43.95s /9.20s|

Seven of the eleven thinking-ON trials exhausted2048. OFF reduced that termination
problem, but BOTH French OFF responses emitted an actual reasoning closer anyway
(253/312tokens including that closer). Their final-only captures are published as
RECOVERED FOR SOURCE REVIEW; original strict off-mode rejection remains unchanged.
Do not report all8 as clean compliant off-mode responses. All six Arabic OFF
answers violated paragraph citation formatting; a correct-looking source ID does
not establish semantic support.

Source-based assistant review separates requested-core correctness, completeness,
whole-answer conditions and citation support/format. These are explicit judgments,
not expected answer-string matching. Semantic adequacy excludes citation FORMAT,
which is reported separately and still prevents product acceptance. In the five
supported Arabic cases, ON had2semantically adequate explanations; OFF had1.
OFF answered the requested core correctly in3/5, but extra false/unclear claims
make that different from whole-answer adequacy. French OFF has requested core2/2
and semantic whole-answer adequacy1/2. These tiny reviewed counts are descriptive.

Examples that prevent promotion:

- Arabic ON NR02 denied shorter probation periods despite the explicit S2 clause.
- Arabic OFF NR12 said annual agricultural work lasts6continuous months instead
  of2496hours/year, mixing leave eligibility with working hours.
- Arabic OFF NR16 invented a6month limitation period from the leave-eligibility
  condition; its opening also contained Chinese text. The source does not give
  that limitation period.
- Arabic OFF NR14 ended with the right2day rate for THIS Arabic source but added
  unsupported statements about an additional2days and one month exceeding6months.
- French OFF FR12 gave the right annual number/missing-weekly observation but
  also attributed a weekly determination to authority where the source says DAILY.

The original experiment used21requests:19scorable records,1lost initial final,
1failed native budget probe. The remaining3planned LFM2 controls were NOT RUN
after source-fidelity failure. There is no newly measured LFM2 comparison. Recorded
scorable output totals23,121tokens; the complete experiment token/latency total is
UNAVAILABLE because the initial lost response has no retained emission metadata.

## Larger thinking budgets

New owner-authorized ledger; thinking ON, no separately forced reasoning cap.
Input unchanged<=1024, total output4096, context6144. Conditional6144-output/
8192-context trials were allowed ONLY after4096exhaustion; neither host case
exhausted4096, so that conditional tier was not spent.

| Host case | Emitted | Reasoning incl. closer | Host wall | Result |
|---|---:|---:|---:|---|
|French FR12|2538|2220|81.31s|Finished; requested annual/weekly distinction and consultation retained. Unasked date/protocol details and quantity-check failures remain.|
|Arabic NR14|3136|2949|85.89s|Finished but materially wrong: treats18 as over20 and returns1.5days despite the supplied inclusive18 clause.|

Larger output budgets can remove exhaustion. They did not establish source
fidelity: the Arabic age/category error persisted after natural reasoning finished.
Structural and quantity replays are separate files; they are not truth judges.

## Physical phone capacity

Same actual FR12 evidence, official Android CPU runtime/model hashes verified on
device, localhost server through ADB.4threads, no root, GPU off, mobile data stays
ON. No app install/update, signing-policy change, permission escalation, driver,
governor, RAM Plus or network change. This does NOT certify isolated offline use.

| Phone configuration | Actual emitted/reasoning | Wall incl. prefill | Native decode | Peak process RSS | Minimum system MemAvailable |
|---|---:|---:|---:|---:|---:|
|2048output/3072context|1323/1122|92.58s|15.97tok/s|2.112GiB|2.704GiB|
|4096output/6144context|1323/1122|89.94s|16.79tok/s|2.151GiB|3.046GiB|

Both emitted the exact SAME final answer. Its requested core is correct, but its
last paragraph invents administrative determination/negotiation of WEEKLY hours.
That extra claim is not in the evidence. Both paragraph citation and quantity
replays pass, demonstrating again that these contracts cannot establish meaning.

This measures an increased configured capacity, not4096actually generated tokens:
the phone naturally finished at1323. It does not measure a worst-case4096decode.
Different system free memory/swap across single runs cannot be attributed solely
to context size. Baseline process VmSwap peaked~52.8MiB; higher run reported0.
The OS file cache, other apps, charging and mobile-data activity were not isolated.
Native generation excludes Granite/retrieval/UI overhead and full-app memory.

Both CPU trials ended at Android thermal status3; before statuses were0and1.
[Android documents status3 as severe throttling](https://developer.android.com/reference/android/os/PowerManager#THERMAL_STATUS_SEVERE).
Cooldown later reached1. Memory fitted these runs, but ~90s for a short answer
plus observed thermal severity does not justify an unqualified comfort claim.
No exact CPU-frequency reduction or hardware utilization percentage was measured.

## CPU/GPU performance extension

The official Android archive had no GPU backend. A separately built Vulkan plugin
uses the exact same llama.cpp commit with pinned Khronos headers and NDK30.
First static-C++ plugin failed on a missing bad_function_call symbol. Shared-C++
repair and matching libc++_shared.so load successfully, detecting Vulkan0 Samsung
Xclipse920. A transient shader-build failure and lower-parallelism retry are retained.
Reported GPU memory is a unified-memory budget and must not be added to system RAM.

All four short probes use the SAME actual retrieved question/prefill,6144context,
256generated-token ceiling and sampler. They deliberately end mid-reasoning and
are NOT answer-quality failures or full answers. Generated reasoning is discarded.

| Native configuration | Prefill tok/s | Decode tok/s | Wall for714input+256output | Thermal before/after |
|---|---:|---:|---:|---:|
|CPU4threads|60.55|15.959|27.88s|1/2|
|CPU8threads|34.92|8.164|51.90s|1/2|
|CPU4+full GPU layer offload|103.14|13.990|25.30s|1/2|
|CPU4+12GPU layers|82.42|7.995|40.71s|1/3|

Verbose loader-only proof confirms Vulkan0 selection and25/25layers placed on
GPU, with993.13MiB model buffer in the actual load. This separate load submits
ZEROquestions/completions; verbosity is raised only for that loader inspection,
so generated private reasoning cannot enter its verbose log. Layer placement is
not proof every graph operation executes on GPU or that GPU occupancy is100%.
CPU runtime detects NEON, ARM_FMA, FP16, INT8matmul, SVE, DOTPROD and REPACK.

GPU improves prefill and the short combined wall, but CPU4 has the highest observed
decode throughput for long reasoning. More CPU threads and the partial split
were slower. GPU/CPU share resources; no exact utilization%, memory-bandwidth
counter or causal bottleneck isolation was measured. These are single samples
with thermal/frequency/other-app variance, not a global hardware optimum.

Peak process RSS is~2.15GiB for CPU,~184MiB for GPUfull and~224MiB for partial.
Those figures are NOT comparable total memory footprints: GPU allocations may
not appear in processRSS. Minimum system MemAvailable was~2.915GiB CPU4,
2.100GiB GPUfull and1.640GiB partial. Use those measurements and the backend
buffer logs together; do not claim GPU uses only184MiB for a1GB model.

The selected long-answer native candidate is therefore CPU4, thinkingON,
4096total output/context6144. One final Arabic NR14 phone run is allocated to
exercise the larger-budget path and review its actual source fidelity. It is a
different question from the FR12microbench; do not compare its total latency
directly with the FR12 timings or call it an independent Arabic evaluation.

That final phone NR14run emitted the full4096tokens and hit the output limit
WITHOUT a natural reasoning closer or separable final answer. Actual active
sequence exceeded the old context range:587input+4096emitted. Peak processRSS
was2.149GiB; minimum system MemAvailable2.385GiB; no input truncation/OOM. This
directly exercises the larger budget, but does not produce a completed answer.

The owner then clarified that the phone was being USED during THIS long run,
while the earlier short CPU/GPU comparisons were UNTOUCHED. Preserve that distinction.
Its387.19s wall and10.98tok/s decode rate are CONTENDED measurements, not idle-phone
benchmarks. Thermal3 was observed during the run and skin temperature41.7C after,
but inference versus user activity cannot be isolated as the cause of the slowdown
or heat. Other use does not erase the actual4096-token exhaustion outcome.

The owner authorized a NEW announced~3minute untouched confirmation, exactly2
short calls CPU4/GPU4 in a separate confirmation-0001ledger after cooldown. No long
answer is repeated and the original allocations/results are not overwritten.
Latency/thermal attribution in this report must include the owner clarification.

The confirmation explicitly used an UNTOUCHED WARM phone, not a cold replication.
Both started and ended at thermal2. CPU4 measured16.467decode tok/s and60.90prefill
tok/s,27.33s combined; GPUfull measured10.548decode and75.28prefill,33.80s combined.
Both actual result records were completed within the approved180seconds (at49.95s
and149.31s). Source hashes, two-call ledger, deadline/duplicate guard tests and
the unchanged native runner snapshot are retained. OS thermal controls stayed on.

CPU4 therefore has the highest observed long-decode rate in both tested pairs.
GPU prefill remains faster, and its original short combined wall was faster;
it did not win combined wall in the warm confirmation. Do not claim a universally
optimal device setting or equal-temperature causal comparison from these samples.
The measured native research profile is saved as experimental-native-phone-profile.json.
It is explicitly QUALITY_GATE_FAILED and does not change APK/default settings.

Final request accounting across separately authorized ledgers:21initial +4higher-
budget +5CPU/GPU (4micro +1long) +2confirmation =32LLM completion requests. Two
initial requests are the unscorable lost final and failed one-token budget control;
six later short probes are performance tests, not answer-quality examples. Model
loads/template/tokenizer calls and Granite query encodings are not LLM completions.
The three original LFM2 controls and two conditional6144-output host calls were
not spent. No additional inference is planned by this experiment.

The experiment establishes available GPU access, measured native configurations,
and larger-budget execution on this phone. It does not establish LFM3 answer
reliability, independent legal approval, worst-case comfort or APK integration.
Neither disabling thinking nor increasing its total room justifies model promotion.

## Evidence and reproducibility locations

All paths below are relative to the private improvement copy, not the preserved
original project. Working directory:
`C:/Users/Fkagf/Downloads/MOR CAPTSONE/PackRAG-Improved-2026-10-27`.

- `artifacts/improvements/lfm3-2026-10-28-0001/`: download/model identities,
  freeze-0001/2/3 and source capsules, all requests/failures, exact19finals and
  actual sources in ACTUAL_ANSWERS_FOR_REVIEW.md, assistant-source-review.json,
  blank independent-review.csv, analysis-records.json and summary.json.
- `artifacts/improvements/lfm3-budget-phone-2026-10-28-0001/`: higher-budget
  frozen inputs, fouractual native records, ACTUAL_ANSWERS_FOR_REVIEW.md,
  quantity-validation-replay-0001.json, model/runtime device hashes, ADB preparation
  log, process memory samples and before/after thermal/battery snapshots.
- `artifacts/improvements/lfm3-gpu-phone-2026-10-28-0001/`: source/header/compiler
  identities, exact CMake commands, build errors/retries, failed/successful GPU
  device probes, plugin hashes, CPU/GPU per-run commands/logs/records and thermals.
- Scripts:lfm3_prepare.py,lfm3_eval.py,lfm3_direct_eval.py,lfm3_report.py,
  lfm3_phone_prepare.py,lfm3_budget_eval.py,lfm3_vulkan_build.py,lfm3_phone_perf.py.
  Phase-specific command JSON/source capsules take precedence over later script
  revisions. Do not blindly rerun exhausted allocations or overwrite experiments.

Initial61focused and1522full host tests passed; recorder repair63focused,
direct-mode16 and higher-budget20 focused tests passed. The host regression gate
passes1532tests in54.52s. Later performance-only logging/full-case CLI additions
are exercised by native device runs;2additional confirmation deadline/duplicate
contracts pass. No product source changed. No independent review, broad-language
accuracy claim, APK integration acceptance, model-only controls or model promotion.
