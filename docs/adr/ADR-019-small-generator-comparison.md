# ADR-019: Compare a small non-thinking generator using the same pack evidence

Date: 2026-10-27. Status: download verified; development comparison completed;
promotion rejected for the tested profiles.

## Evidence and decision

The goal is better grounded answers, useful retrieval and practical phone latency.
LFM's recorded MSA outputs retain category/qualification errors after complete
evidence, larger reasoning budgets, plain Arabic prompting and a four-case vendor
sampling diagnostic. Sampling corrected one sector comparison but did not establish
adequate performance across the four cases. Do not spend indefinitely on small
prompt changes while assuming the generator is sufficient.

The owner explicitly authorized the approximately 1.3 GB comparison download after
the purpose was explained. Test **Qwen3.5-2B in non-thinking text mode** on the host,
before integrating it into the app. The official model supports non-thinking mode
by default and multilingual text; published model scores do not prove PackRAG
performance. The existing pinned llama.cpp source contains a qwen35 implementation;
actual artifact loading/template compatibility still need verification.

Base model: https://huggingface.co/Qwen/Qwen3.5-2B
Quantized artifact publisher: https://huggingface.co/unsloth/Qwen3.5-2B-GGUF

- Revision: `f6d5376be1edb4d416d56da11e5397a961aca8ae`
- File: `Qwen3.5-2B-Q4_K_M.gguf`
- Bytes: `1280835840`
- SHA-256: `aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223`
- Vision projector/extra vision files: excluded; this comparison is text only.
- Storage: ignored local `models/comparison/qwen35-2b/`; no publication.

## Comparison and integration gates

1. Verify bytes/hash, GGUF architecture and official embedded template. Record
   compatibility failures rather than silently upgrading the runtime or template.
2. Use the same complete frozen MSA questions/sources and country/date/language
   context; budget final answers appropriately for non-thinking mode. Record the
   distinction from LFM's reasoning allocation and actual combined token costs.
3. Review every final for correctness, conditions/categories, completeness,
   unsupported additions, citations and unsupported-question handling. No fixed
   target-answer string matching or model judge. Existing cases are development,
   so a successful comparison requires fresh questions before promotion.
4. Only a quality-qualified candidate proceeds to actual phone latency/memory and
   integrated application tests. Measure speed; do not infer it from model size.
5. Keep original weights, baseline paths and historical evidence reproducible. A
   download is not a model switch. Model-capability contracts, native loading and
   output parsing need a separately tested integration if promotion is justified.

Downloaded bytes/hash verified. GGUF inspection confirms `qwen35`, 24 blocks,
2,048 hidden dimensions and Q4_K_M type. The embedded template hash differs from
the current pinned official template only in its tool-call argument iteration
branch (mapping handling). This text-only comparison requests no tools. Require
exact ordinary-text render parity against the official template before any
generation; retain both hashes and templates. Do not claim byte-identical templates.
Nine budget/final-output boundary tests passed. Ten fresh development questions
on the familiar articles were written before the first Qwen completion; they are
not independent legal review or unseen documents.

## First pilot failure and bounded repair

The first four vendor-recipe outputs contain material source errors and one cap
exhaustion. Do not advance fresh evaluation or phone promotion from those results.
Check tokenizer special boundaries and then isolate a plausible general cause:
temperature 1 / presence penalty 2 can discourage reuse of source words and source
IDs in this task. This is a hypothesis, not an established attribution to sampling.

A **separate four-call** greedy/no-penalty contrast is authorized by the active
improvement goal: identical model, renderer, prompt token IDs, source passages,
context, output ceiling and seed. Change sampler to temperature-only at zero, no
presence penalty, no top-k filtering. The first four-call allocation remains four;
the comparison ledger now allows exactly four additional calls (eight cumulative).
No retries or fresh cases until source-based review of this contrast. Record every
failed output and avoid claiming that model size or a format check proves quality.

The greedy contrast improved fluency/termination but retained the false shorter-
probation prohibition and fabricated limitation-period/increment claims. Fresh
evaluation is therefore held. A final bounded **two-case thinking control** on
F02/F08 tests whether this same checkpoint needs reasoning: unchanged messages and
greedy/no-penalty sampling, official thinking prefix, native 512-token reasoning
budget and 1,536 total emitted-token ceiling. Context remains 3,072. This is two
additional calls, ten cumulative comparison calls; no automatic repeats. Actual
closing-token partitions must remain within budget and reasoning text is discarded.
The official card warns of thinking loops for this small checkpoint, so a missing/
reopened closing marker, cap exhaustion or failed source review cannot be promoted.

The final owner knowledge packs are still excluded. No corpus expansion or change
of required MSA scope is authorized by this comparison.

All ten calls above completed. Greedy improves fluency but still fails source
fidelity; the two thinking controls both exhausted 1,536 emitted tokens. ADR-020
then bounds a separate two-call complete-layout control (twelve cumulative), also
failed. Full source-based review, costs, checked template/tokenizer boundaries and
limitations: `docs/GENERATOR_COMPARISON_REVIEW_2026-10-27.md`. No Qwen app integration,
fresh-question generation, additional download or phone speed claim follows.
