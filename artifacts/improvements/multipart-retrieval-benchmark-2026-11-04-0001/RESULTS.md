# Cross-domain multi-evidence retrieval benchmark

**Disposition. Keep the existing ranker and selector.** The ranker produced a complete shortlist on 114 of 124 supported or partially supported development questions. Diagnostic prompt selection retained all labeled evidence on 100 of 124, including 25 of 41 questions needing multiple passages. The inexpensive selector pilot recovered two repair cases and regressed one Labour Code case. It failed the cross-domain gate.

## Setup

- 142 host questions in four cohorts. The 117 law, repair and software questions retain the reviewed labels from the earlier cross-domain replay. The 25 new synthetic repair questions use 48 chunks across 18 fictional manuals for six similar device models, with explicit single, compound, dependent, partial and unsupported cases. The old repair corpus still has only two chunks. The new corpus is a controlled stress fixture. The team has no independently labeled repair validation set from this run. Law labels largely identify articles and include an exact sibling-span requirement for the known Article 105 case. Repair-guide labels identify guides. Software and synthetic repair requirements identify specific chunks, allowing reviewed alternatives where present.
- Used real pinned Granite embeddings, SQLite BM25, dense top 24, sparse top 24, RRF with offset 60, and the existing merged shortlist cap of 16 per pack plus applicable exact identifiers. One verified active pack per question. The ordered shortlist matched all 117 saved rankings. Required spans and fixture inputs were frozen before measurement and were never supplied to the retriever or selector.
- Used the host Grounded v1 prompt builder and pinned LFM2.5 native tokenizer with caps of four chunks, 1,200 evidence tokens and 1,536 prefill tokens. Those caps match the Android quotes profile. Its prompt formatting differs. The run measures host evidence preparation. There were zero completions and no Android run.
- Measured two paths. **Normal focused admission** applies the existing relevance gate before packing. **Ranking diagnostic** allows the actual shortlist into the same prompt builder so admission on uncalibrated test packs does not conceal ranking and packing effects. The diagnostic never calls generation. An admitted passage or prepared prompt does not establish semantic support or answer acceptance.
- The experimental selector used the existing explicit request splitter and weighted word overlap with the second request, plus a small first-request overlap term to retain scope. It preserves the first non-exact hit, protects exact hits and skips conflict pools. It can move one existing candidate forward. It used one query embedding total, like baseline, and neither expanded the shortlist nor followed added links. There is no production code or format change.

## Results

Complete evidence means at least one labeled alternative for each supported part is present. Partial questions are scored on their documented parts. Recall@4 is mean requirement recall per supported question, before admission or token packing.

| Cohort | Recall@4 | Complete at branch union | Complete in shortlist | Complete in four-chunk diagnostic prompt | Selector pilot | Complete after normal focused admission and packing |
|---|---:|---:|---:|---:|---:|---:|
| Labour Code | 84.93% | 68/73 | 63/73 | 58/73 | 57/73 | 2/73 |
| Existing repair guides | 100% | 16/16 | 16/16 | 16/16 | 16/16 | 9/16 |
| Software reference | 92.86% | 14/14 | 14/14 | 11/14 | 11/14 | 0/14 |
| Synthetic repair stress | 86.51% | 21/21 | 21/21 | 15/21 | 17/21 | 0/21 |
| All supported and partial cases | 88.04% | 119/124 | 114/124 | 100/124 | 101/124 | 11/124 |

Across the 41 questions with multiple labeled requirements, complete evidence survived on 25 with the baseline and 26 with the pilot. In the new repair fixture, the baseline covered 3/8 explicit compound questions and 4/5 dependency questions. The pilot moved explicit compound coverage to 5/8. Both arms included a different device’s passage in 16 of 21 supported or partial synthetic repair questions. The two partial cases retained their documented part in both arms. No answer was generated to assess handling of the missing part.

All four packs are marked `UNCALIBRATED`. Normal focused admission relies on exact identifier matches for these packs. It prepared 13 prompts overall. Eleven contained complete labeled support and two were existing repair questions requesting undocumented specifications. The two Labour Code prompts explicitly named their article. The zero-prompt software and synthetic repair outcomes reflect their absent relevance calibration and exact identifiers. They coexist with strong shortlist coverage. The 2/18 negative prompts are admission outcomes, with answer correctness unmeasured.

Of 24 incomplete baseline diagnostic prompts, five first lost evidence at the sparse/dense branch union, five at fusion or shortlist cutoff, and 14 after the shortlist. For all 14 downstream losses, an offline test packed just the known necessary passages from the same shortlist within the identical caps. The labels were used only for that offline check. Increasing the budget could change baseline coverage, but the existing budget can hold complete evidence for these 14 when selected appropriately.

| Cohort | Granite embedding p50 / p95, ms | Actual retrieval p50 / p95, ms | Experimental selector p50 / p95, ms |
|---|---:|---:|---:|
| Labour Code | 12.21 / 21.19 | 89.63 / 96.29 | 0.021 / 0.422 |
| Existing repair guides | 13.71 / 16.82 | 1.53 / 2.25 | 0.024 / 0.324 |
| Software reference | 12.13 / 16.84 | 4.72 / 5.58 | 0.023 / 0.595 |
| Synthetic repair stress | 11.85 / 15.85 | 2.93 / 3.33 | 0.022 / 0.439 |

Selector cost excludes the one-time term index, tokenizer calls and model latency. These are single-pass host timings. Mobile latency was not measured.

## Source review of changed cases

| Case | Observed effect |
|---|---|
| REP-12 | The baseline retrieved cover-cleaning passages for both pumps and skipped the required Noro P42 leak check. The pilot selected that check alongside Vela P42 cover cleaning. |
| REP-14 | The baseline spent three positions on restart procedures for other devices. The pilot added the Vela P40R leak stop warning and still included two other devices. |
| GPU-NEW-02-fr | The second sentence asks what triggers “these three deadlines,” referring back to dismissal. The pilot promoted Article 13 and displaced required Article 63. The four-chunk baseline had all three required articles. |
| GPU-NEW-05-fr | The pilot exchanged an annual-leave-adjacent distractor for another passage, preserving the two labeled requirements. |
| SR03 | Both whole repair guides remained in the prompt, with only order affected. |
| SW-08, SW-13 | The pilot changed ancillary build passages and retained both required software passages on each case. |
| REP-08 | One of two required passages reached each prompt. The pilot did not recover full sensor replacement and verification support. |

Two other failure examples. The shortlist contained a valid n-gram minimum-occurrences passage for SW-09, but the four selected passages covered neighboring features. In REP-18, the shortlist contained Vela P42 isolation, cartridge replacement and verification, while both selectors omitted the replacement and included another model’s isolation passage. The per-case audit has the selected and required source locations. The corresponding cohort JSON has the original text and selection decisions.

## Reproduction and next gate

The scored run is `run-0002`. `run-0001` could not access the local tokenizer because the sandbox blocked loopback. The scored retry used a loopback-only server and permitted `/apply-template` and `/tokenize` after startup. The audit recorded 1,455 template calls, 4,365 tokenization calls and zero completions. The first test invocation could not write pack extraction files in the sandbox system temp directory. With test temp directed to the workspace, all 86 targeted tests passed in `contracts-0002.xml`.

From the repo root, set `PYTHONPATH` to the repo and use the workspace `.venv-pack` Python to run `benchmark.py`. Use a copy of the benchmark folder or extend the accepted run names in a copy of the script for a new run. Use `review.py <run-directory>` to reproduce the case audit in a directory without an existing audit CSV. The benchmark records source, pack, policy and script identities in `frozen.json`, with pack hashes and measured results in `summary.json`. Each cohort JSON retains rendered evidence, shortlist membership, candidate order changes, oracle outcomes and timings.

Keep the shortlist-first baseline. The next isolated test should distinguish applicability from coverage. First test pack-defined scope such as equipment model or software version on fresh near misses. Then test bounded, verified companion links and a selector that retains shared question scope. Evaluate each change separately under the same cap, require gains across fields and check that simple and unsupported cases hold up. Pack calibration needs its own relevance and negative labels. This benchmark did not introduce calibration thresholds or run any dependent generation or device gate.
