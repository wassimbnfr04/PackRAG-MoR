# ADR-018: Test vendor sampling before changing generator architecture

Date: 2026-10-27. Status: diagnostic implementation/preparation.

The current goal requires source-faithful MSA answers and useful phone performance.
Increasing reasoning to 1,024 in the prior frozen experiment ended thinking
naturally but retained category/condition errors. The unchanged checkpoint's
[official card](https://huggingface.co/LiquidAI/LFM2.5-2.6B) recommends temperature
0.1, top-k 50 and repetition penalty 1.1. The recorded diagnostic used greedy
temperature-only sampling and repetition penalty 1. This untested difference is
cheaper to isolate than downloading or integrating another model.

Run four seen difficult MSA cases F02/F04/F06/F08 using exactly the saved prompts,
token IDs, canonical sources, model/template/runtime, 1,024 reasoning and 2,048 total
token ceiling. Change only the sampling configuration: penalties → top-k → temperature,
temperature 0.1, top-k 50, repetition penalty 1.1, explicit 64-token repetition
window (the pinned server default). Retain seed 0. Verify the server's actual
echoed settings; do not assume that setting a penalty without its sampler applies it.

Maximum **four new completion calls**, one sample per case; no retries or prompt
tuning. This is a separate goal-authorized diagnostic allocation. Prior MSA,
English/French and answer-quality call ledgers and ceilings are unchanged. Preserve
the complete baseline and new finals for source-based review. Never save private
reasoning. No automatic semantic acceptance or model judge.

Assess requested facts, extra claims, conditions/categories, completeness and
citations separately. The four cases are seen development failures; any improvement
requires fresh validation before promotion. One stochastic sample does not prove
robust superiority. If this fails to address the demonstrated errors, use that
evidence to justify a controlled generator comparison rather than repeating small
prompt changes indefinitely.

This host generator diagnostic is independent of I2's pending phone availability:
it uses already frozen evidence, not changed retrieval or an unvalidated Android
path. Software regressions have passed. No production/Android sampler changes or
model downloads are made by this ADR.
