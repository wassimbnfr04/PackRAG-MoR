# Cross-domain retrieval comparison

**Decision. Retain the current ranker.** No experimental variant improved complete evidence in more than one cohort, and the existing repair corpus cannot distinguish the variants. The experiment is isolated from the application runtime and pack format.

## Research and implications for PackRAG

| Primary research | What it motivates here |
|---|---|
| [BEIR](https://arxiv.org/abs/2104.08663) | Keep a lexical baseline and compare by domain. Higher mean accuracy of costly reranking across that benchmark does not establish a useful phone tradeoff. |
| [Bruch et al., hybrid fusion](https://arxiv.org/abs/2210.11934) | Rank fusion is sensitive to its parameters. Compare branch depth and rank weighting separately. Their score-fusion findings do not validate a particular setting for Granite and SQLite. |
| [BRIGHT](https://arxiv.org/abs/2407.12883) | Real questions across fields can require reasoning just to locate evidence. Include vocabulary mismatch and indirect requests. The paper's reasoning-based gains do not establish an affordable local query-rewriting policy. |
| [HotpotQA](https://aclanthology.org/D18-1259/) and [QASPER](https://aclanthology.org/2021.naacl-main.365/) | Evaluate the set of supporting passages. Separate questions with one sufficient passage from questions needing several sections or sources. Allow valid alternate support. |
| [Carbonell and Goldstein, MMR](https://www.cs.cmu.edu/~jgc/publication/MMR_DiversityBased_Reranking_SIGIR_1998.pdf) | Avoid spending the evidence allowance on repeated material. The inexpensive lexical novelty contrast tested here is not MMR and cannot establish that a passage answers a part of the question. |
| [HiChunk](https://aclanthology.org/2026.acl-long.1372/) and [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) | Test how document structure and evidence length affect results. Increasing context indiscriminately can hurt, and these studies did not use PackRAG's generator or phone. |

The shared objective is to carry applicable, complete evidence from any pack into the generator within a phone budget. Pack-specific wording and legal relationships are examples of pack data. They are not prerequisites for the shared retriever. This experiment tests generic ranking and selection with no field-specific query rules.

## Method

- 80 existing Labour Code questions, including 73 supported or partial and 7 unsupported, with the existing 600-chunk French source pack. Labels mostly identify articles. The known Article 105 sibling-span case requires both physical spans.
- 21 existing repair questions, including 16 supported and 5 unsupported, against the two whole-guide development chunks. This fixture checks replay behavior and has a ceiling at top four. It cannot establish that a ranking policy generalizes to realistic repair manuals.
- 16 newly written software documentation questions, including 14 supported and 2 negative controls, against 166 chunks from 10 vendored llama.cpp documents. Source sections include options, tables and procedures. There is no hand-written graph, search vocabulary or exact alias in this fixture. Questions and required anchors were saved before ranking. The labels are assistant-authored development judgments and the corpus and questions are not an independent held-out test. The test archive uses the existing fixture builder and an ephemeral signing key. It is not a release pack.
- Each question uses one actual pinned Granite embedding, SQLite BM25 and the exact dense dot-product search. The baseline was asserted equal to the real retriever including candidate relevance and ambiguity. All 80 Labour Code rankings also matched the historical chunk lists. All arms use the existing merge, conflict, deduplication and cap logic. The same branch scores are shared across arms to isolate ranking behavior.
- Baseline uses 24 results per branch and RRF offset 60. The three rank variants use 64/60, 24/10 and 64/10. The lexical coverage variant keeps the baseline shortlist, first hit and exact hits. For remaining positions it adds the share of newly matched query vocabulary, weighted by inverse document frequency, to inverse baseline rank. It requires no additional embedding or generation call. The prototype uses corpus-wide normalized search-text term postings built once per pack. Posting build cost is outside the per-query timings, and this implementation has not been profiled on Android.
- Scores are for physical ranked chunks before actual runtime admission and token packing. The top-six comparison is a diagnostic and does not claim identical prompt contents to the earlier grouped benchmark. Top-four recall is macro recall over per-question labels, with alternative chunks credited once per requirement. The novelty arm's top-four score refers to its reordered selection. Negative controls do not contribute to recall. All traces include raw rankings, relevance flags and source text. No source was injected based on labels. There were zero generator calls, and no phone timings or answer acceptance claims.

## Results

Complete required evidence at six, with macro Recall@4 in parentheses.

| Variant | Labour Code | Repair | Software documentation |
|---|---:|---:|---:|
| Baseline | 60/73 (84.93%) | 16/16 (100%) | 13/14 (92.86%) |
| Wide search | 59/73 (83.56%) | 16/16 (100%) | 13/14 (92.86%) |
| Lower RRF offset | 60/73 (85.16%) | 16/16 (100%) | 13/14 (92.86%) |
| Wide search and lower offset | 61/73 (84.47%) | 16/16 (100%) | 13/14 (92.86%) |
| Lexical coverage | 59/73 (82.42%) | 16/16 (100%) | 14/14 (92.86%) |

The wide search increased full Labour Code coverage in the union of branches from 68/73 to 71/73. The merged shortlist fell from 63/73 to 62/73. Top six fell from 60/73 to 59/73. The lost question asks how to show a work relationship without a signed contract. The necessary proof provision moved from third to outside six when more weak two-channel matches competed for space. The wide plus lower-offset arm recovered the penalty provision in GPU-NEW-06-fr, at fifth, with a slight loss in macro Recall@4. This ranking stage took median 3.37 ms on the host versus 1.96 ms for baseline on the Labour Code, excluding the embedding, branch scoring and any phone overhead.

The novelty arm brought in the documented minimum-occurrences flag for software question SW-09, where the original top six mostly contained nearby n-gram methods. The same rule dropped the notification procedure in DEV-052-fr. The baseline had hearing, notification and court-deadline provisions together. Novel vocabulary rewarded unrelated evidence even though it was of no help for the notification part. All variants missed the final Article 105 clause at the merged shortlist. Broadening and diversifying are distinct levers and neither repaired that structural omission.

At the first point of failure, five Labour Code questions were incomplete at the branch union, five more at the merged shortlist, and three more at six. The only incomplete software question had its support in the merged shortlist. Earlier native-tokenizer work had already identified losses between shortlist and prompt on both law and repair. The shared problem to investigate next is loss of relevant support between those stages, while tracking discovery failures separately. Two of the five repair negatives had a relevance-flagged candidate in all variants. This is a retrieval signal, not a generated answer or false acceptance count.

The scored run is `run-0003`. The first fixture build exceeded the Granite input limit on long documentation sections. The second uncovered a blank title from a document that starts with whitespace. The final runner uses the actual tokenizer to bound fixture spans and takes the first Markdown heading as title. `review.py` separately tightens the Article 105 label to require both physical spans and credits three equivalent SW-09 passages. The reviewed scores above are unchanged by those two corrections. Earlier output folders were retained. The relevant product contract suite passed 40 tests in `contracts.xml`.

## Gate before changing the shared runtime

1. Extend the evaluation across realistic multi-document repair and a different reference corpus. Freeze exact support spans and valid alternate passages before scoring. Include wrong-device/version neighbors, simple lookups, compound requests and unsupported details. Keep an independent review split. Existing law and software cases are regression evidence.
2. Use the real host runtime and tokenizer to record presence of each support span at branch union, shortlist, admission and the actual prompt under a fixed token cap. Add an oracle packing check using labels only offline. This separates selection mistakes from requests that cannot fit within the budget at all. Measure per-domain Recall@4, complete prompt evidence, out-of-scope passages and host median/p95 latency. Audit misses and adverse changes by reading the question and source text.
3. Compare one bounded selection change against the existing pipeline. Preserve whole-question scope, protect the strongest applicable evidence, and test whether replacing redundant material with independently relevant support improves actual prompt coverage. Keep evidence eligibility and conflicts enforced. A document-structure feature should have a real benefit on different kinds of packs before it enters the shared path. Any subsequent decision on pack schema or production selection goes to the owner with the paired results.
4. Only a passing candidate proceeds to paired generation with the same model, prompt, and generation limits. Manually judge substantive answers against the exact evidence, including omissions and unsupported claims. After a host pass, measure runtime cost on the phone before promotion.

From the repository root with the workspace virtual environment and pinned local Granite assets, run `python <experiment directory>/replay.py` with a fresh run folder (extend the accepted run names in a copy if needed). `review.py` reads `run-0003` and writes separate new reports with exclusive creation. Review documents and artifacts are local test evidence.
