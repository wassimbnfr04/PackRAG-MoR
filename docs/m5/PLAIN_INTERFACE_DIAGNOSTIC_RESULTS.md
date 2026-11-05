# Four-call plain-interface diagnostic

25 October2026. Owner explicitly approved this diagnostic after reviewing the
failed structured A/Bpilot. **The simpler interface helped some behaviors, but
did not fix source-faithful explanation. No product profile is promoted.**

## What actually ran

Exactly4new sequential host completions, on the same seenP01/P04/P06/P07questions.
The original12-call ledger and all historical results remain unchanged; the new
ledger is in `artifacts/answer-quality/plain-interface-0001/native-calls.jsonl`.
Combined experiment count is16of38, not an additional38-call allocation.

The harness opens the same signed `inputs-0003/annotated.kpack`. For each case it
checks that the source chunks, order, hashes and complete canonical text equal
the prior A-run's selected evidence. It supplies those same full passages with
onlyS1/S2source labels. Original Darija/MSA questions are retained byte-for-byte.
No new retrieval, source text, translation, corpus, model or embedding is used.
In these four cases the hand-selected passages reproduce the already correct
retrieval result, not an improvement in retrieval recall.

The model-facing interface uses readable QUESTION/CONTEXT/VERIFIED_EVIDENCE
sections and ordinary cited prose. No Q/U/BIDs, question decomposition, bundle
lookup, model selection call or JSON output grammar is used. The system prompt
keeps the earlier English semantic instructions to use MSA, preserve conditions,
avoid outside facts and answer directly; the JSON instructions are replaced by
plain-answer/citation/missing-part instructions. It is saved exactly in
`frozen.json`; every exact user message is saved in `cases.json`.

Model GGUF, official chat template, pinned Windows CPU runtime and8threads remain
unchanged. Context3072/prefill1536/evidence1200/maximum4chunks, generated1536,
native reasoning256, temperature0, temperature-only sampler, repetition penalty1,
seed0, top-p1 and cache_promptFalse remain unchanged. No vendor-recommended
sampling changes, longer thinking or new model were tested.

Implementation is a new diagnostic harness only; product runtime/defaults and
previous profiles are untouched. It reuses the existing CONTROL free-text native
transport so the same backend verifies the reasoning cap; CONTROL's own-knowledge
system is **not used**. These are evidence-supplied diagnostics, not model-only
controls. All states are DIAGNOSTIC_COMPLETED_UNVERIFIED; automatic product
acceptance is never run. No output is silently repaired or rewritten.

## Source-based findings

The assistant read each actual question, all supplied passages and the complete
unedited answer. Correctness, completeness and citation support are separate
judgments; no expected-answer string comparison or model judge is used. The
independent4-row review sheet remains blank. Exact answers and source text:
`artifacts/answer-quality/plain-interface-0001/ANSWERS_FOR_REVIEW.md`.

| Case | Improved behavior | Remaining failure |
|---|---|---|
| P01notice | Arabic; correct daily2days versus monthly8days, with the one-week premise stated | Adds overly broad wording that time worked is irrelevant; must be read within the question's eligibility premise |
| P04maternity | Produces an explanation rather than copying the question | Still English; transforms MORE FAVOURABLE provisions into unspecified provisions that can LIMIT the entitlement—a substantive direction error |
| P06sectors | Correct44weekly/2288annual versus2496annual distinction; uses bothS1/S2correctly | Adds a10hour daily limit but drops the source's statutory-exception qualification; adds unrequested details |
| P07partial | Explains seniority increment and30day cap, uses both sources, explicitly declines to compute net pay without inputs | Changes same enterprise to same job; summary changes age≤18to age<18; drops the favourable-provision qualifier when expanding base entitlement |

Three answers are Arabic versus1of4in A. The main requested content/limitation
handling is substantially correct in3cases; P04remains substantively wrong.
All4use only known source IDs, but known IDs do not establish claim support.
Under the original question premise P01is provisionally adequate with a scope
warning. None is a fully clean source-faithful output across every added claim.
These are raw diagnostic judgments, not product acceptance counts. Do not
compare a diagnostic completion flag with A/B's contract acceptance as if theyC
were the same measure.

P04is the clearest localization result: the full favourable-provision passage
was only59evidence tokens, with301prefill tokens. It still generated the wrong
directional interpretation and answered in English. That cannot be explained by
a missing retrieved provision, the selector dropping a passage, an indirect
bundle mapping, JSON grammar or final-output truncation in this run. It does
**not** prove the weights are inherently incapable: the English instructions,
fixed reasoning cap and sampler remain possible causes not isolated here.

P06andP07show a second pattern: the model can express the main rule but changes
or omits qualifications when adding detail or summarizing. The complete source
contains those qualifications. More source collection would not supply the
missing information; it is already in the prompt.

The prior selector/interface contributed avoidable failures: plainP07now gives
a real partial answer instead of binding seniority to the salary request and
echoing question fragments. But no individual cause among JSON decoding, ID
indirection, input layout, selector removal and changed output instructions can
be assigned a causal percentage from this combined interface ablation.

## Measured host cost and validation

| Case | Prefill | Evidence | Actual total emitted | Reasoning partition | Host generation wall |
|---|---:|---:|---:|---:|---:|
| P01 |430|183|437|257|18.58s|
| P04 |301|59|423|257|16.88s|
| P06 |496|255|552|257|23.73s|
| P07 |446|207|631|257|25.00s|

Total4calls,2,043emitted tokens,1,028reasoning-partition tokens,84.19seconds summed
generation wall time. The reasoning partition includes the closing token, so257
is within the native256budget's verified closing allowance. Every call stopped
normally with EOS; no input or output truncation occurred. All final answers
and native budget/count/timing records are saved; private reasoning is omitted.

For the same seen cases, Aused4calls/1,834tokens/88.18seconds, B8calls/2,045tokens/
119.21seconds. Plain output is not necessarily shorter: it removes reference-ID
repetition but permits longer prose. These single observations do not establish
a speed distribution or equal-quality performance advantage. Generation timing
includes prefill and completion, excludes server startup, source verification,
file hashing and retrieval. No Android/phone performance inference is made.

Harness contracts passed5tests before inference. Final full regression:
**1,385passed,0failures/errors/skips**,37.73seconds, in `plain-regression-0001`.
The frozen preservation map checks16,651existing artifact/product/config/Android/
owner-edit files. Original failed-pilot decisions and ledgers remain unchanged.

## Decision

Keep the plain presentation as evidence that unnecessary interface burden can
be removed. **Do not promote it as an answer-quality solution.** The remaining
demonstrated bottleneck is faithful interpretation and qualification preservation
under the current generator/prompt/configuration, with a separate language-
compliance failure. The retriever and absence of source facts do not explain
these specific failures.

The next variables to isolate, if authorized, are instruction language, reasoning
budget and sampling; change one at a time on the demonstrated failures before
concluding that a different model is needed. None was changed or tested here.
The10frozen new questions,2repair scenarios,2model-only controls, Android tests,
publication and corpus expansion remain held. No further model calls are running.
