# Bounded coverage context gate — 29 October 2026

Status: **FAILED DEVELOPMENT CONTEXT GATE; STOPPED BEFORE GENERATION**.
The approved experimental host profile was implemented and software contracts
pass, but manual inspection and actual context measurement expose two remaining
required-source omissions. No real answer was generated, accepted, refused or
semantically judged. No Android/model/default/profile-budget promotion occurred.

## Binding owner requirements

Every generated final will be read manually against its actual retrieved and
selected sources before assigning experimental acceptance/rejection. Runtime
contract rejection and source-based adequacy are separate records; even a rejected
final must remain available safely for review. Contract acceptance is not proof
of truth. No hidden reasoning is saved and no missing final is reconstructed.

Trace any hallucination through source data, raw retrieval, admission, selection,
actual prompt budgeting, generation and validation. Explain the demonstrated
problem and proposed fix BEFORE applying it; no silent tuning/retry loop. Further
major architecture/model/default/budget changes require owner consultation.

The generator remains frozen LFM2.5, official template, existing pinned host native
runtime, greedy temperature0 and unchanged French limits: context3072, full
prefill1024, generated2048 total, separate native reasoning cap1024. These pins
support reproducible comparisons, not a guarantee of correct or bit-identical
answers across all platforms. No new generator-consistency claim was tested here.

## What changed under the approved plan

- New opted-in `development-coverage-context-v1`, separate from older profiles.
- Verbatim bounded request spans and at most two extra query embeddings, reusing
  the real retrieved candidate vectors; no per-part semantic search or LLM call.
- Existing calibrated eligibility retained; UNCALI ranked context remains an
  explicitly warned development permission, not a confidence/sufficiency result.
- Declared parent/requires/annotation/conflict companions can be fetched directly
  from verified pack identities outside the semantic candidate pool. Closure is
  bounded at depth4/32visited/32new fetches; missing/ineligible dependencies and
  unresolved or member-changing conflict interpretations reject.
- Roots and companions form a mandatory union before exact tokenizer budgeting.
  Independent requested roots cannot be silently dropped to fit. Original fused
  retrieval ranks remain distinct from local selection order; fetched members
  have no invented sparse/dense/fused rank.
- Constructor rejects the structured multi-phase protocol on this new profile.
  Existing defaults, old admission profiles, historical packs/evidence, and Android
  code remain unchanged in this milestone.

Relevant implementation: `product/packrag/coverage_context.py`, `admission.py`,
`prompt.py`, `runtime.py`; harnesses `scripts/coverage_metrics.py` and
`scripts/coverage_context_eval.py`. ADR-028 records the approved boundaries.

## Measurement and metric definitions

The39 French/repair questions from the earlier57-case audit were each passed
through actual PackRAG.answer under focused, ranked-three and new coverage
profiles:117 context runs. Actual Granite encoding, FTS/dense/RRF, verified packs,
dependency handling and the pinned LFM2.5 native tokenizer/template were used.
Native completion requests were forbidden at the transport boundary. The hook at
the generation boundary captured the prepared prompt then returned the explicit
`RETRIEVAL_ONLY_CONTEXT_READY` measurement state; it is NOT an accepted answer.

Every117 run reached that boundary; no input budget failure occurred. Maximum
prefill: focused996, ranked1021, new coverage962. Actual requests after startup:
544apply-template and1632tokenize, zero completion. No phone was accessed.

The earlier57 rankings were also scored for Recall@4 and companion metrics. MSA
uses the preserved earlier18 records only; this is not a new Arabic-profile run.
All57 are developer-authored seen diagnostic data on tiny packs, not independent
or held-out relevance gold. No expected answer strings or gold source IDs were
given to the runtime.

Recall@4 is the fraction of labeled required source identities among the first4
unique ranked identities. Standard Precision@4 divides by4 even for a corpus
with fewer than4 results; available-result precision is reported separately.
MRR is reciprocal rank of the first labeled required identity. Binary nDCG@4
uses the same source requirements. Complete coverage requires ALL labeled
requirements, unlike MRR or one-hit retrieval success. Missing-specification
questions have no answer-bearing requirement, so recall/MRR are undefined there.
Topical-context precision and unsupported-with-context are separate from support
precision and never certify answerability or wrong-answer acceptance.

| Existing cohort | Supported | Recall@4 | Precision@4 | Available-result precision | MRR | nDCG@4 |
|---|---:|---:|---:|---:|---:|---:|
| French law |12|100%|25%|25%|1.000|1.000|
| MSA law, historical records only |12|100%|29.17%|29.17%|0.917|0.938|
| Repair |8|100%|25%|50%|1.000|1.000|

The4 added compound French probes also have Recall@4=100%, Precision@4=50%.
The5 added repair probes have Recall@4=100%, Precision@4=40%, available precision80%.
These results do not measure large-corpus or Moroccan/repair general accuracy.
The older repair corpus contains only TWO whole-guide digest chunks.

## Actual complete coverage after final prompt budgeting

| Supported cohort | Focused0.025 | Ranked-three | New bounded coverage |
|---|---:|---:|---:|
| French, existing12 + compound4 |13/16|16/16|15/16|
| French compound4 alone |1/4|4/4|3/4|
| Repair, existing8 + new5 |12/13|13/13|12/13|
| Repair compound3 alone |2/3|3/3|2/3|

The repair aggregate conceals a regression swap: focus misses RX03 but retains
RX04; new coverage retains RX03 but misses RX04. It is not a clean repair improvement.
All profiles still supply context to all6 unsupported French and4 unsupported
repair questions. Some are genuinely topical missing details, others wrong-device
or unrelated; this is context admission, not observed accepted hallucination.
The earlier ranked-three native maternity contamination remains unresolved by
this context-only result; its perfect source coverage is not a reason to promote it.

Encoder calls over39 questions: focused39, ranked39, new63; maximum new3calls per
question, as specified.12questions were split, including some single procedures.
New profile median coverage-stage time on split cases19.62ms on THIS host; this
includes the two extra embeddings plus closure. No phone latency inference follows.

## Manual diagnosis before any further repair

**FX04: subject lost in part scoring.** The original question asks annual paid
leave by age/service, then the seniority increment and ceiling. The first span
retains annual leave and selects231. The isolated second span says only
`quelle majoration pour ancienneté et quel plafond s'appliquent ?`.
Its highest cosine is article143=0.813515, versus232=0.799636. Manual reading of
the actual selected143 confirms it is a minimum hiring-age provision, not the
requested leave increment. The raw whole-question ranking already had231 and232
in top2. New context selects231+143 and loses232. Attribution: decomposition/part
ranking and selection; NOT absent data, raw retrieval loss, token overflow or LFM.

**RX04: compound request missed.** The question asks the tools/precautions for
both a portable-computer fan and cycle inner tube, explicitly saying to keep the
two sets separate. The conservative matcher does not extract two requests and
falls back to the whole question. It selects only the tube guide; the fan guide
is present in raw top2 but absent from the actual prompt. Attribution: request
detection/fallback allocation; NOT generation or budget failure.

**RX02: risky over-split despite covered sources.** `How should I remove and
replace a punctured inner tube...` becomes `How should I remove` plus the remainder.
Both spans happen to select the tube guide here, but the first lost its object.
Source coverage passes; manual inspection still identifies a general parser risk.
Thus source-ID metrics alone do not qualify the parser.

These are context defects, not newly observed hallucinations: no model answer
exists. Manual final-answer review remains required when generation is authorized
by a passing context gate. All actual prompts, request spans/scores, source texts
and state records are available in the versioned evidence directory.

## Proposed next repair — NOT APPLIED

Bring this change back to the owner before continuing:

1. Preserve the original question's scope alongside each focused request in the
   embedding input, using question text only; do not invent a rewritten subject
   or inject gold evidence. Keep a maximum of two extra encoder calls and the
   same input/prompt budgets. Compare this against isolated spans rather than
   assume it works or introduce an arbitrary score-blending constant.
2. Tighten splitting of action conjunctions so a shared-object procedure is not
   split merely at `and replace/clean`. If an explicit multiple-request cue is
   present but safe spans cannot be extracted, test a bounded two-group fallback
   from the existing whole-question ranking instead of silently using one group.
   This fallback may admit irrelevant groups and therefore needs negative and
   single-procedure regression measurements; it is not a guaranteed solution.
3. Recheck all seen cases plus freeze a small new set of subject-dependent,
   single-procedure and compound cases before testing that repair. No new model,
   reranker, larger context, corpus expansion or native completion is proposed.

Do not apply these changes silently, promote the current profile, claim generator
quality, or spend real-answer inference on this failed context version.

## Validation and evidence custody

Final host regression:1559passed,0failures/errors,46.78seconds;
`artifacts/improvements/coverage-2026-10-29-regression-0003.xml`.
The earlier focused40-pass run preceded the final single-call guard test.

Preserved failures: the first focused run had one test whose3-word first clause
intentionally triggered the conservative minimum-length fallback; the test input
was corrected to a4-word clause to exercise the intended two-span bound, with no
parser change. Initial full run had333failures/149setup errors, all containing
sandbox permission/access errors. A workspace temporary directory resolved those;
the next run passed1557but failed the sandbox-blocked bootstrap hard-link test.
The final run used the required local permissions and passed every1559test.
No validation/security check was weakened or skipped.

Evidence: `artifacts/improvements/coverage-context-2026-10-29-0001/`.
`frozen-before-measurement.json` freezes questions, labels, code/config/pack hashes;
`records.jsonl` contains117actual runtime/context results and source texts;
`historical-recall4.json` contains57source-based metric records;
`summary.json` records the failed gate and zero native completions.
No historical output was rewritten. The local native server finished and closed.
