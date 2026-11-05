# Four-model PackRAG GPU benchmark results

The host run completed all 320 planned generations on the RTX 4090 Laptop GPU. Each of the four checkpoints received the same 80 questions and automatically retrieved French passages. Each used its embedded chat template. The run covered 74 French and six English questions, including 18 fresh development questions. The official Gemma 4 E2B IT QAT Q4_0 checkpoint was the only new weight download. See PROTOCOL.md for the checkpoints, prompts, runtime and prior preflight attempts.

## Execution

| Model | Answers | Median host seconds | Median decode tok/s | Median reasoning tokens, estimated | Median emitted tokens, native | Forced reasoning closes | Output-cap stops | Peak sampled GPU memory, MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LFM2.5 2.6B reference | 80 | 5.96 | 208.3 | 824 | 1,211 | 1 | 0 | 1,787 |
| Gemma 4 E2B | 80 | 6.09 | 163.3 | 684 | 963 | 1 | 0 | 1,718 |
| LFM3 1.7B | 80 | 12.44 | 253.3 | 2,625 | 3,099 | 24 | 1 | 1,261 |
| Qwen3.5 2B | 80 | 22.48 | 198.9 | 3,976 | 4,374 | 78 | 14 | 1,526 |

Host request timing includes prefill and generation. GPU memory is the highest sampled total usage for the host GPU during each arm. Forced reasoning closes are counted from native logs. Exact emitted token counts come from native usage. The reasoning-text partition is retokenized and therefore approximate.

The matched reasoning ceiling varied from 3,113 to 4,359 tokens across questions, reserving 1,024 output tokens for the answer plus the separate 16-token safety margin. All four arms used the same ceiling for any given question. Every native prompt count matched its frozen rendered count. All 320 rows satisfy the request caps. The highest total native context usage was 5,984 tokens.

All seven unsupported questions received a response beginning with the abstention marker in all arms. Exact marker-only compliance among those seven was LFM3 7, Qwen 7, Gemma 3 and LFM2.5 0. Exact markers also appeared on four supported LFM3 cases and one supported Gemma case. These protocol figures are distinct from substantive abstention quality. The strict bracketed citation counter also differs from manual traceability when a model emits a parenthesized citation.

## Retrieval and source review

The top four ranked hits reached 85.62% article-level macro recall and contained all labeled articles for 59 of 73 supported or partial questions. The final prompt reached 87.90% and 61 of 73. Nine of the twelve incomplete prompts lacked an article even in the top 16. Three had the article at ranks 11–13. See RETRIEVAL_REVIEW.md for the exact cases.

I manually reviewed the 18 fresh questions in each arm and additional seen examples against the supplied sources. INITIAL_SOURCE_REVIEW.md records the question-level observations. This was an unblinded diagnostic review and does not provide a quality pass rate for all 320 drafts. The complete blinded review set is available for a separate evaluation. Labels specify required source articles and support categories. The review used the question and source text to assess claims, with no predefined answer strings.

| Diagnostic case | What the answers show |
| --- | --- |
| 05:30 ordinary and rest-day overtime, GPU-NEW-15-en | All four misapplied the time bands or rest-day rates despite receiving Article 201. Gemma also answered in French. Qwen hit the output cap. |
| 20:30 ordinary overtime, GPU-NEW-04-fr | LFM2.5 gave the right 25% and 50% headline values but its proof line attached the wrong time band to agriculture. Gemma gave 100% for agriculture. Qwen and LFM3 listed correct ordinary rates but did not reliably apply them to the given hour. |
| Dismissal indemnity with eleven and a half years, GPU-NEW-01-fr | Article 52 was missing. All four also made independent mistakes when applying the supplied indemnity bands, fraction rule or pay basis. Qwen assigned 240 hours to the 11–15-year band. LFM3 was unfinished. |
| Dismissal appeal based on a signature date, GPU-NEW-09-fr | LFM3 cleanly gave the receipt trigger, 90 days and the missing receipt date. The other models gave the central rule but introduced an unrelated deadline or used the full-abstention marker despite answering a supported part. |
| Maternity and missing agreement, GPU-NEW-16-en | Gemma and LFM2.5 cleanly gave the 14-week standard, preserved more-favourable terms and flagged the missing agreement. Qwen gave the central answer with redundant caveats. LFM3 contradicted its own stated exception. |

Gemma is competitive with LFM2.5 on host latency and uses fewer reasoning tokens under this profile. It still makes material source-application errors. Qwen's much larger realized reasoning spend did not avoid those errors and substantially increased latency and truncation. LFM3 gave clean results on some partial and unsupported questions but also made material scope and language mistakes. The matched results provide no basis to replace the current reference model. A quantitative whole-set quality ranking, independent review and phone measurements remain open.

## Evidence files

- blinded-answers.json contains all 320 answer and evidence pairs, grouped by question and ordered by neutral ID. manual-review-template.csv has one row per answer. review-key.json reveals the checkpoints.
- matched-plan.json contains all matched evidence selections, exact prompt hashes and caps. retrieval.jsonl contains the original ranked retrieval snapshot.
- scored-0001 contains exact model outputs, timings, native server logs, GPU samples and launch settings.
- mechanical-summary.json contains the complete structural and performance aggregates. RETRIEVAL_REVIEW.md and INITIAL_SOURCE_REVIEW.md explain the principal failure modes.
