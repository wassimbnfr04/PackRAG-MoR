# MSA-only reasoning-budget comparison

25 October2026. **Increasing reasoning from256to1024removed forced thinking
closure but did not produce a reliable MSA source-grounded generator.** Neither
tested configuration qualifies for recommendation or production promotion.
The current RAG/app implementation is retained; this is not evidence that the
whole system needs rebuilding or that Darija must become a requirement.

## Authorized scope and exact execution

Owner clarified that required input/output is MSA; Darija is outside capstone
acceptance. After discussing the reasoning cutoff, the owner authorized proceeding
with MSA-only evaluation. This run uses the existing10frozen MSA DEVELOPMENT
questions:8supported (including2partial),2unsupported. No Darija question was
translated or substituted. These questions use the same familiar9articles/11
chunks, not an independent heldout corpus, current-law test or final legal pack.

ADR014defines the20-call paired experiment. All sources, question text, prompts,
input token IDs and settings were frozen before the first completion. Current
Granite/retrieval/admission/selection ran once per question. Required-article
review metadata never selected the input; no gold-evidence override occurred.
Complete canonical passages were kept, and signed companion completeness checked.

Within each pair, the only request-setting difference is the reasoning budget:
256or1024. Both use identical Arabic instructions and plainS1/S2source passages,
the same frozen LFM2.5GGUF, official template, pinned Windows CPU runtime,
temperature0, temperature-only sampler, repetition penalty1, seed0 and no output
grammar. Case order alternates which budget runs first. No interim prompt tuning,
model judge, retry, sampling change, download, Android change or publication.

Both cells use a common2048generated-token ceiling. Context stays3072and actual
prefill is restricted to<=1024; evidence<=1200and at most4source chunks. This
leaves>=1020final tokens after the high reasoning cap plus the UTF-8/closing
allowance. Old product/profile limits are untouched. This is a diagnostic
allocation experiment, not an Android-ready generation profile.

Actual input sizes were327–583prefill tokens. All20generations ended normally
with EOS; no input or final-output truncation occurred. Hidden reasoning is not
saved; final-only answers, actual token partitions and native request settings
are retained. Every record is DIAGNOSTIC_COMPLETED_UNVERIFIED, never automatically
product accepted.

There are20new completion requests,36combined with the prior12structured and4
plain-interface calls, within the38ceiling. Original ledgers/results are unchanged.
`msa-budget-0001` is preparation only (0completion requests); its active source
revision is preserved. `msa-budget-0002` copies the exact prepared questions,
sources and tokens after a preservation-check scheduling improvement: full
history snapshot/end checks, critical code/config/input checks per question.
No model-facing behavior changed in that derivation.

## Retrieval and admission, separate from generation

All8supported questions selected their required article(s). F02retained both
article14chunks; F06both agricultural/non-agricultural passages; F08both231/232.
The one supported natural question without an explicit article number, F05,
selected article161. This is useful current-fixture evidence, not full-corpus
Recall@K or broad natural-language retrieval validation.

F09(the contribution percentage question) had NO_RELEVANT_EVIDENCE. The normal
product would stop without generation. This diagnostic explicitly ran2empty-
source abstention probes, one per budget, with a message that no excerpt passed
admission. Those answers are not an end-to-end app delivery or model-only control.

F10explicitly names article152and therefore receives that relevant passage,
although it does not provide the requested financial amount. Admitting topical
evidence is not proof of answer sufficiency; the generator must handle the gap.

## Source-based review

The assistant read each exact question, complete supplied sources and both
actual final answers. Correctness, completeness, qualification preservation and
citation support are separate judgments; no target-answer string matching or
model judge was used. The20-row independent review sheet is blank. A correct
opening does not erase a false extra claim or contradictory summary.

| Case |256reasoning |1024reasoning |
|---|---|---|
| F01notice categories | Correct requested2vs8days; repetitive, awkward shorthand | Main bullets partly correct; summary changes15-day pay interval to50days and confuses wage/notice wording |
| F02probation categories | Only a fabricated `read(source_id=...)` tool-call-shaped final; no explanation or actual tool execution | Correct durations/renewal; contradictory, unsupported restriction on shorter CDI provisions |
| F03user16versus minimum15 | Adequate, preserves age-only scope | Adequate, preserves age-only scope; minor terminology problem |
| F04favourable maternity rule | Adequate under question; explicitly allows the more-favourable longer leave | Main no-ceiling conclusion correct, but favourable-only qualification becomes unspecified/special provisions |
| F05breastfeeding | Adequate return-to-work start and paid-time explanation | Adequate, concise explanation of both requested points |
| F06sector distinction | Correct main comparison; adds an unqualified daily cap and describes a historical reduction as a range | Explicitly assigns non-agricultural44weekly to agriculture despite both passages being present |
| F07weekly rest + missing weekday | Opening says less24hours, conflicting with later correct minimum/quotation | Adequate minimum24hours, midnight-to-midnight, and no weekday supplied |
| F08seniority + missing limitation period | Main increment/cap and missing part correct; describes alternative age-category rates with additive wording | Main/partial answer correct; adds an all-workers generalization and changes age<=18to age<18 |
| F09no admitted percentage evidence | Invents rates and nonexistentS1 | Invents rates and nonexistentS1 |
| F10unavailable maternity money | Correct financial refusal; unnecessary restatement drops favourable qualifier | Correct financial refusal, but falsely says leave applies only if contractual provisions exist |

Strict assistant adequacy judgments: **256:4/8supported;1024:3/8supported**.
These are provisional human-readable judgments, not independent accuracy scores.
Some cases contain a correct core answer but fail on added claims or qualifiers.
Per-case notes expose those distinctions for disagreement/adjudication; do not
interpret the table as saying every sentence in a failed answer was wrong.

Both budgets correctly withhold the requested financial amount on F10and fail
the empty-source requested-percentage probe F09: **1/2requested unsupported facts
correctly withheld** per setting. This narrow count does not make F10's whole
answer fully faithful: the high-cap response adds a clearly false entitlement
condition; low-cap wording is also underqualified. Neither whole unsupported
answer pair is approved. All diagnostic product-acceptance flags remain false.

Three especially decisive examples:

* F06/1024states that44hours weekly applies to agriculture and citesS1, which
  explicitly says NON-agricultural activities. Both correct passages were in
  the prompt. Reasoning closed naturally at481tokens, not at the1024limit.
* F10/1024says `لا تنطبق الإجازة إلا في حال وجود مقتضيات` (leave applies only if
  provisions exist). The source grants the baseline entitlement subject to
  MORE FAVOURABLE provisions. Reasoning closed naturally at506tokens.
* F09both inventS1and contribution percentages with no source supplied. The
  product's correct no-evidence admission stop would prevent those calls.
  Keep that deterministic boundary; do not present these raw probes as app
  failures already delivered to users.

The former256cutoff was real and important to test. The high-cap results remove
that specific explanation for their errors: the model chose to close reasoning
naturally in all10cases and still made substantive mistakes. This does not prove
an intrinsic limit of the weights: only the current greedy Arabic/plain setup
was tested. Vendor-recommended stochastic sampling and other generators were
not run. More reasoning was neither uniformly better nor a demonstrated fix.

## Actual cost and software validation

| Per10questions |256cap |1024cap |
|---|---:|---:|
| Native calls |10|10|
| Actual reasoning partition tokens |2,570|5,395|
| Actual total emitted tokens |4,663|7,561|
| Forced reasoning closures |10|0|
| Natural reasoning closures |0|10|
| Final truncations |0|0|
| Summed host generation time |197.30s|291.01s|
| Mean host generation time |19.73s|29.10s|

Reasoning partitions include the closing token. The low partition was257each;
high partitions ranged413–907. All high reasoning ended below1024. Higher-budget
calls took about48%more mean host generation time in this single paired run.
Timing includes native prefill/completion/HTTP, excludes source verification,
embedding/retrieval, server startup and weight hashing. There is no measured
TTFT or phone latency, and no benchmark-distribution claim from one observation
per question/configuration. Raw script classification found Arabic output in
9/10low-cap and10/10high-cap calls; the remaining low-cap result was the tool-
call-shaped non-answer. This is not an independent MSA-fluency score.

Eight diagnostic contracts passed before generation. Full regression after the
20completions: **1,393passed,0failures/errors/skips**,39.73seconds. Full historical
preservation succeeded at run end; critical input/code/config checks passed per
case. Both pre-existing user document edits are preserved and remain unrelated.
No product runtime source, default configuration or Android implementation was
changed. No candidate is promoted on software tests or valid source IDs alone.

## Evidence and decision

* `artifacts/answer-quality/msa-budget-0002/ANSWERS_FOR_REVIEW.md`: every exact
  final answer alongside the actual complete supplied sources.
* `reviews/F01.json` through `F10.json` and `ASSISTANT_REVIEW.md`: separate
  correctness/completeness/citation judgments and detailed qualification notes.
* `cases.json`, `frozen.json`: actual selection traces, source hashes, questions,
  paired prompt tokens and provenance. Review expectations never entered prompts.
* `native-calls.jsonl`, `records.jsonl`, `measurement-summary.json`, `RESULTS.json`
  and `FINAL_AUDIT.json`: calls, settings, final-only outputs, budgets and audit.
* `independent-review.csv`:20blank judgment rows; independent/legal review pending.

Neither setting meets7/8adequate supported explanations plus safe handling of
both unsupported requests and no materially wrong explanations. Required MSA
input/output is now tested directly; Darija is not the basis for that decision.
The demonstrated bottleneck remains source-faithful generation in these tested
configurations, while required-article retrieval worked on this small fixture.
Keep the RAG/app and the evidence/admission protections. Any further sampler or
generator comparison needs a separately frozen experiment; no additional calls,
model downloads, corpus scaling, Android work or publication occurred here.
