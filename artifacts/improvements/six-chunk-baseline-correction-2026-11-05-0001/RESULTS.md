# Correction to the agreed six-chunk benchmark baseline

The previous 142-question prompt benchmark used the older four-chunk Grounded profile. That run measured four chunks, 1,200 evidence tokens and 1,536 prefill tokens. The owner had selected the newer host configuration with six chunks, a 2,400-token prefill ceiling and 6,000 total context tokens. The old run therefore does not establish the latest baseline's complete-prompt coverage or selector regressions. Its outputs are retained as historical measurements.

## Corrected method

The scored correction is `run-0002`. Replayed all 142 existing frozen questions with their existing packs, labels, Granite, BM25, dense search and RRF. All shortlists were asserted equal to the previous replay. The 80 Labour Code prompts reproduce the latest matched model comparison exactly, including selected physical chunk IDs, LFM2.5 native prompt counts and rendered prompt SHA-256. This uses the original system prompt, LFM2.5 weights and llama.cpp b11960 Vulkan runtime on the RTX 4090 Laptop GPU. Total context is 6,000, prompt ceiling 2,400, boundary margin 16 and final reserve 1,024. The runner permits only template and tokenizer requests after startup and makes zero completion requests.

The latest planner keeps retrieved pieces of a common article together and chooses the longest prefix that fits six physical chunks and the prompt ceiling. This article grouping is reproduced without changes for Labour Code. For the other fields, use a declared parent section if available and otherwise keep chunks individually. A whole manual is not automatically an indivisible evidence unit. Non-law citation headers use the source title and locator. The system instruction is the same. For these additional fields this is a generic extension of the law benchmark harness, not a replay of historical generated answers.

A controlled four-chunk arm uses the same 2,400-token ceiling, system prompt and grouping so the effect of chunk count can be measured. The old four-chunk diagnostic used a different prompt and smaller token limits, so its absolute result should not be treated as the controlled chunk-count comparison. The unchanged selector pilot and the synthetic repair scope filter are also scored at six. Ordinary uncalibrated admission remains outside this retrieval diagnostic, as in the historical six-chunk model comparison.

## Corrected results

| Cohort | Complete support at four with same prefill | Complete support at six | Six-chunk selector pilot | Complete multi-evidence at six |
|---|---:|---:|---:|---:|
| Labour Code | 58/73 | 60/73 | 60/73 | 10/17 |
| Existing repair guides | 16/16 | 16/16 | 16/16 | 5/5 |
| Software reference | 13/14 | 13/14 | 13/14 | 6/6 |
| Synthetic repair stress | 15/21 | 18/21 | 19/21 | 10/13 |
| Total | 102/124 | 107/124 | 108/124 | 31/41 |

Macro requirement Recall@6 is 90.59%. Recall@4 remains 88.04% because that ranking metric is independent of final prompt size. Complete six-chunk evidence is 86.29% over all supported or partial cases, and 75.61% on the multi-evidence subset. The old 100/124 and 25/41 values describe the older four-chunk diagnostic only. The shortlist remains complete on 114/124.

Six chunks recover five complete prompts compared with four at the same prompt ceiling, with no complete-prompt losses. The gains are DEV-051-fr, DEV-052-fr, REP-08, REP-12 and REP-13. The selector pilot recovers REP-14 and loses no previously complete prompt at six. Its earlier Labour Code regression is absent at this budget. Its gain is confined to the synthetic repair cohort, so cross-domain promotion is still unestablished.

With six chunks, the synthetic repair baseline supplies complete support on 18/21 supported or partial questions, and includes another device's passage on 19/21. Applying the same experimental exact-device scope before ranking reaches 21/21 complete prompts and zero wrong-device passages on this synthetic seen set. This differs from the four-chunk 15/21 to 20/21 result. It does not establish real-world device, intent, admission or answer accuracy.

The Labour Code value is 60/73 under the reviewed labels, versus the earlier 61/73 article-identity score. The reviewed labels require both exact Article 105 spans for DEV-039-fr. Representing the article with only one span no longer passes. All 80 historical six-chunk prompts themselves match exactly.

Among 17 incomplete six-chunk prompts, five first lost evidence at the branch union, five at the shortlist cutoff and seven after the shortlist. The earlier count of 14 shortlist-to-prompt misses applied to the older four-chunk profile. This correction does not rerun the earlier offline oracle, eager-link or conditional-bundle probes under the new budget. Those four-chunk findings must retain their budget qualifiers.

## Audit and durable state

`run-0001` is an unscored adapter attempt. It incorrectly generalized article-level source grouping to all retrieved pieces from a whole repair manual or software document, causing artificial empty and incomplete prompts. That issue was found before reporting corrected results. Its source snapshot and outputs are preserved. `run-0002` fixes that adapter and again reproduces all 80 law prompt identities. `frozen.json` records the source and pack hashes and `summary.json` records aggregate metrics and forbidden-completion count. Each cohort JSON retains selected IDs and canonical evidence, prompt hashes, counts, case labels and arm results. `case-audit.csv` exports every question and its coverage.

Use the agreed six-chunk, 2,400-prefill, 6,000-context baseline for subsequent host comparisons. Explicitly label every lower-budget ablation. The compiled application's historical configuration is a separate implementation state and cannot silently redefine the evaluation baseline. Product integration and new policy choices require their own validation. The current correction changes research scripts and documentation.
