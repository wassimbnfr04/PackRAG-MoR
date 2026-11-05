# LFM vendor-sampling review — 27 October 2026

The recommended sampling recipe did **not** establish adequate MSA grounded-answer
quality. One of four seen cases became substantively adequate; condition/category
errors remained in two others, and one failed to finish cleanly. Keep the current
application sampler unchanged and compare a different small generator under ADR-019.

## Exact scope

Four new calls, F02/F04/F06/F08 from the frozen MSA development batch. The questions,
complete canonical source passages, input token IDs, Arabic system prompt, country/
date context, GGUF, official template, native binary, context and budgets were held
constant. Reasoning cap 1,024; generated cap 2,048; context 3,072. Prior baseline
outputs were reused, not regenerated or overwritten.

The changed sampler is penalties → top-k → temperature: temperature 0.1, top-k 50,
repetition penalty 1.1, explicit 64-token repetition window and seed 0. Native echoed
settings were verified on every call. This follows the three settings recommended
by the [official LFM card](https://huggingface.co/LiquidAI/LFM2.5-2.6B); the repetition
window is the pinned server's default, not an additional vendor quality guarantee.
Five input-budget/variable-isolation contracts passed before inference.

Evidence: `artifacts/improvements/quality-sampling-2026-10-27-0001/`, including the
before-inference source capsule, frozen cases, native call ledger, exact baseline/
new post-delimiter outputs and independent source passages. This is a separate
four-call allocation; the earlier 56-call answer-quality series remains unchanged.

## Source-based assistant review

These are qualitative judgments after reading each question, source and output.
No reference-answer string matching, model judge or independent legal approval.
The four cases were already seen; they are not independent heldout data.

| Case | Requested substance | Whole-source faithfulness and completion | Judgment |
|---|---|---|---|
| F02 probation | No clean completed final | Hit 2,048 tokens after forced closure; reopened a thinking marker in the post-delimiter output and continued analysis-like text | Unusable; not a valid delivered answer |
| F04 favourable maternity provision | Correct main conclusion that fourteen weeks is not an absolute ceiling | Repeatedly broadens the more-favourable condition into unspecified “special provisions,” allowing a reading wider than S1 | Inadequate qualification preservation |
| F06 agricultural sector | Correctly distinguishes the absence of an agricultural weekly figure and the 2,496 annual figure | Factual passages are supported by S1/S2; repetitive, but no demonstrated substantive contradiction | Substantively adequate with supported citations |
| F08 seniority/partial limitation question | Correct increment/cap in the summary and correctly discloses no limitation period | Adds the younger-category rate to the general rate in one passage, then changes the inclusive eighteen-year boundary to under eighteen | Inadequate; wrong additions/conditions |

Only F06 is adequate on whole substantive content in this batch. Correct main
points in F04/F08 do not erase contradictory or underqualified additions. The
diagnostic never automatically accepted any response into the product.

F02's `final_only` field in the raw diagnostic means the segment after the first
closing marker, not proof of a valid final. That segment contains a reopened
control block and is an unusable emission. It must not be presented as an accepted
answer. The budgeted initial reasoning partition was not saved. Both product output
validators already reject reopened thinking/control markers; the new comparison
recorder also omits such a segment from its displayable final and retains a hash.

## Separate content quality from formatting and cost

F06's factual paragraphs cite the right sources, but its standalone presentation
heading can fail the older “every paragraph has a citation” rule. That is a possible
format false rejection, not evidence that its requested annual/weekly facts are
wrong. Fixing headings alone would not repair F04/F08 or the unfinished F02.

| Case | Host wall seconds | Emitted tokens | Reasoning partition | End |
|---|---:|---:|---:|---|
| F02 | 76.98 | 2,048 | 1,025 | Forced reasoning closure; output cap |
| F04 | 36.49 | 983 | 613 | Natural reasoning closure; EOS |
| F06 | 43.58 | 1,166 | 928 | Natural reasoning closure; EOS |
| F08 | 38.35 | 995 | 607 | Natural reasoning closure; EOS |

Total 5,192 emitted tokens, of which 3,173 fall in the initial reasoning partitions.
These are host observations, not a controlled phone benchmark. One seeded sample
per seen case cannot establish statistical superiority, and unsupported-question
handling was not measured in this four-case batch. No promotion gate is passed.

The approved next step is a bounded Qwen3.5-2B non-thinking comparison with exact
source evidence, followed by fresh development questions only if the pilot merits
it. The broader objective still requires natural-query retrieval, actual app
integration and physical-device speed/memory evidence.
