# Qwen3.5-2B host comparison: source-based development review

Date: 2026-10-27. Decision: **do not promote this checkpoint/profile into the app**.
The approved download completed and passed size/SHA-256 verification. Twelve actual
host calls are recorded. None of the four tested configurations passes the pilot.
LFM remains the installed application model; its documented MSA weaknesses remain.
This result does not establish that all Qwen variants or larger models would fail.

## Artifact, runtime and controls

Base: <https://huggingface.co/Qwen/Qwen3.5-2B>. Quantization publisher:
<https://huggingface.co/unsloth/Qwen3.5-2B-GGUF>.
Q4_K_M, revision `f6d5376be1edb4d416d56da11e5397a961aca8ae`,
1,280,835,840 bytes; SHA-256
`aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223`.
Local ignored file: `models/comparison/qwen35-2b/Qwen3.5-2B-Q4_K_M.gguf`.
No projector, further model, Android model replacement or publication.

Use the existing pinned Windows CPU llama-server, commit
`19e28a27702117d8f2eb16b825b9a308111f67d9`, binary SHA-256
`85f3a187114b08f8c97e6718cc5e166f43cd5ebb04c754f6e818605e62a225bd`.
Eight threads, GPU layers zero, context 3,072, no prompt-cache reuse, seed zero.
Weights load successfully as `qwen35`; metadata records 24 blocks, hidden size
2,048 and a 262,144-token advertised context. We did not benchmark that context.

The artifact's template differs from the pinned official base template in a
tool-call argument iteration branch. No tools are requested. Exact ordinary-text
render parity against the pinned official template is asserted before generation.
Tokenizer special-token audit finds no extra BOS/EOS appended to these text
prompts. Full hashes, templates, IDs and the audit are retained. This rules out
the checked template/token-boundary mismatch; it does not prove every quantization
or native numerical operation correct.

Reuse F02/F04/F06/F08 from `artifacts/answer-quality/msa-budget-0002/cases.json`.
They are **seen development cases**, not independent holdout questions. Exact
Arabic instructions, questions, complete supplied source chunks, source identities,
MA/reference-date context and order remain frozen. This isolates generation after
evidence supply: no live retrieval, pack expansion, evidence pruning, model judge
or comparison with predetermined answer strings. It does not measure user-query
retrieval quality. Ten newly written development questions remain unrun because
the seen-case gate failed; their familiar articles are not unseen documents.

## Sequence and budgets

1. Vendor non-thinking recipe: four calls; temperature 1, top-p 1, top-k 20,
   presence penalty 2, repeat penalty 1, native sampler chain explicitly checked.
   1,024 generated tokens per call; prefill at most 1,536.
2. Greedy non-thinking contrast: four calls; identical prompt token IDs and
   budgets, temperature-only sampler at zero, no presence penalty/top-k filtering.
   This changes several sampling settings together, so it cannot attribute an
   effect to temperature or presence penalty individually.
3. Bounded thinking contrast: only F02/F08, two calls; same messages and greedy
   settings with official thinking prefix. Actual native reasoning budget 512,
   total emitted ceiling 1,536. Both closing-token partitions were 512; both
   nevertheless exhausted the total ceiling without a usable finished answer.
4. Complete-unit layout contrast (ADR-020): only F02/F08, two calls; return to the
   exact non-thinking greedy settings and ceiling. Load the pre-existing signed
   annotated development pack, validate spans/hashes, retain **every** unit of
   each original source chunk and insert blank lines between units. Assert every
   non-whitespace prompt character is unchanged. No gold selection, semantic
   relabeling, exception suppression or canonical/embedding mutation.

All twelve call starts are in the append-only comparison ledger. A failed pilot
stopped dependent fresh evaluation. Follow-up allocations are separately bounded
diagnostic contrasts, not hidden retries counted as successes. Source capsules
and frozen inputs precede each run. Initial hidden reasoning is discarded; hashes,
token partitions, complete displayable finals, stop states and timings remain.
An untagged post-delimiter analysis-like continuation can still occur, so delimiter
closure alone is not evidence of a finished answer. Nothing is semantically
accepted by this recorder.

## Actual costs

Times are single-run host request walls after server startup/model loading. They
are not end-to-end app startup, energy, memory, phone measurements or stable speed
estimates. Reasoning counts below include the closing delimiter partition.

| Profile | Case | Prefill | Emitted | Reasoning partition | Wall seconds | Native end |
|---|---|---:|---:|---:|---:|---|
| Vendor direct | F02 | 526 | 238 | 0 | 11.702 | EOS |
| Vendor direct | F04 | 403 | 427 | 0 | 16.276 | EOS |
| Vendor direct | F06 | 612 | 208 | 0 | 10.730 | EOS |
| Vendor direct | F08 | 555 | 1,024 | 0 | 36.468 | limit |
| Greedy direct | F02 | 526 | 175 | 0 | 8.928 | EOS |
| Greedy direct | F04 | 403 | 296 | 0 | 13.103 | EOS |
| Greedy direct | F06 | 612 | 286 | 0 | 12.781 | EOS |
| Greedy direct | F08 | 555 | 527 | 0 | 21.714 | EOS |
| Thinking 512 | F02 | 524 | 1,536 | 512 | 53.222 | limit |
| Thinking 512 | F08 | 553 | 1,536 | 512 | 53.255 | limit |
| Complete layout | F02 | 535 | 251 | 0 | 11.876 | EOS |
| Complete layout | F08 | 559 | 427 | 0 | 17.513 | EOS |

Totals: 6,931 emitted tokens in twelve calls; 1,024 initial reasoning-partition
tokens in the thinking contrast. All settings are checked against native echoed
generation settings. Greedy/direct fluency improves relative to the vendor recipe,
but this is not sufficient for reliable explanations.

## Review against the supplied sources

This is assistant source-based development review, **not independent legal review**.
Correctness, requested completeness and citation support are assessed separately.
The exact questions, final answers and supplied evidence are published together in
each run's `ANSWERS_FOR_REVIEW.md`; `records.jsonl` retains the same text and metrics.

| Profile/case | Source-based content finding | Completeness | Citation/contract finding |
|---|---|---|---|
| Vendor F02 | Falsely denies the explicitly permitted one-time renewal; corrupts category wording | Shorter-duration point not faithfully addressed | Rejected; malformed/missing citation binding |
| Vendor F04 | Adds unsupported four-week/medical rules and muddles the fourteen-week favourable-provision exception | Does not provide a reliable qualified conclusion | Rejected; citations do not rescue unsupported claims |
| Vendor F06 | Correct annual 2,496 hours/no supplied agricultural weekly figure, but inserts unsupported/confused family/women/category language | Requested core present; explanation inadequate | Projected old format check accepts; demonstrates that acceptance is not semantic correctness |
| Vendor F08 | Wrong quantities/deadline claims in an unfinished response | Incomplete | Native cap; unusable |
| Greedy F02 | Fifteen days versus three months and renewal correct; invents an absolute prohibition of shorter durations despite S2 expressly permitting shorter periods | One required point wrong | No valid citations; rejected |
| Greedy F04 | Correct requested conclusion: fourteen weeks is not a bar to a more favourable provision; lists the three source instruments. Extra gloss/loose 'other conditions' wording prevents calling it a perfectly faithful explanation | Requested core covered | Uses `(S1)` rather than valid `[S1]`; rejected |
| Greedy F06 | Correct annual/agricultural versus weekly/non-agricultural distinction and supported distribution/pay details | Adequate for the requested comparison | Valid bound S1/S2 citations; projected format acceptance |
| Greedy F08 | Replaces the 1.5-day/five-year increment with two days; invents a 30-day claim deadline from the leave-duration cap | Fails partial-answer obligation; missing deadline should have been disclosed | Missing citations; rejected |
| Thinking F02/F08 | Neither produces a completed usable final within the declared budget | Both incomplete | Both capped; no quality score inferred from continued analysis-like text |
| Layout F02 | Still prohibits shorter periods; also changes one day per week into one month per week for fixed-term contracts and changes the six-month boundary | Required point wrong, plus unrequested erroneous details | Some valid citations, uncited factual paragraph; rejected |
| Layout F08 | Still invents the 30-day deadline and confuses monthly entitlement with the five-year seniority increment; adds unsupported exceptions | Required increment and missing-information handling wrong | Missing valid citations; rejected |

The supplied article 232 says **one and a half days per complete five years,
continuous or otherwise**, capped at thirty total working days of leave. It does
not give a limitation period for claiming compensation. The layout contrast kept
this full text. The supplied article 14 also retains the shorter-period clause.
Therefore missing retrieval cannot explain these particular generated reversals.
Scope ambiguity should result in a qualified answer, not an invented prohibition.

## Interpretation and next gate

This checkpoint is faster and sometimes clearer on this host, but its tested MSA
source fidelity is insufficient. No profile passes all required supported/partial
behaviours, and no fresh or unsupported-question quality result is claimed.
Whitespace presentation alone does not repair the demonstrated errors. Bounded
thinking also does not establish a fix; larger caps would need evidence and would
conflict with the unmeasured phone latency goal if assumed free.

Do not conflate this with retrieval: the earlier natural questions could rank the
right passage first and still be blocked by uncalibrated admission. Continue that
independent defect with retrieval-only measurements, not further inference or a
blanket threshold bypass. The core must keep explicit source provenance and must
not represent a structurally valid answer as semantically verified.

## Reproduction and evidence inventory

Base directory: `artifacts/improvements/generator-comparison-2026-10-27-0001/`.
The weights are intentionally ignored, not bundled into Git/source distributions.

- `download-result.json`, `model-source.json`, GGUF/template/tokenizer audits and
  pinned official files identify the downloaded artifact and checked compatibility.
- `native-calls.jsonl` accounts for all twelve completions.
- `pilot-0001/`, `pilot-greedy-0001/`, `pilot-thinking512-0001/`,
  `pilot-layout-0001/` each contain a frozen manifest, source capsule, raw final
  records, exact-answer review document and summary. Earlier files are unchanged.
- `contracts-layout-0001.xml`: 21 focused contracts pass, including full source
  retention, span integrity, non-thinking budgets and final/thinking boundaries.
- `scripts/comparison_host.py` owns and closes only its own localhost server.
  `scripts/improvement_generator_compare.py` freezes, checks and records inputs.
  Each mode has an exact prior-ledger count; re-running into the same output or
  silently retrying beyond the allocation fails. A new experiment needs a new
  versioned directory and explicit allocation rather than modifying these records.

The final two calls have finished and their owned server has closed. ADB's current
unrestricted inventory is empty; no phone instrumentation was launched during
these controls. Phone speed, memory, stability and integration remain pending.
