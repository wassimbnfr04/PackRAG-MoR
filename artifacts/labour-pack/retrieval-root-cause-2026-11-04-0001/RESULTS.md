# Retrieval root-cause report

I replayed all 80 original questions with the hash-verified French Labour Code pack and pinned Granite encoder. Every returned chunk ID, order, relevance flag and ambiguity flag matched the frozen benchmark. The trace records full BM25 and dense ranks before either branch is clipped, the rank in their fused union, the saved top-16 result and the exact evidence passed to the four models. Required-article labels were used only after retrieval to inspect the results. This was a host-side, retrieval-only investigation.

## First point of loss

| Stage | Questions | Missing article occurrences | What happened |
| --- | ---: | ---: | --- |
| First-stage search | 5 | 5 | The article was outside the first 24 results of both BM25 and Granite. It never entered fusion. |
| Fusion and top-16 cutoff | 4 | 5 | One branch found the article, but it received a fused rank between 17 and 43. |
| Final evidence selection | 3 | 3 | The article survived at rank 11, 12 or 13. The benchmark passed six higher-ranked chunks to the model. |
| **Total** | **12** | **13** | One question missed two articles. |

The missing articles all exist in the benchmark pack and are eligible. All 600 chunks were eligible for every replayed query. Each failed prompt contained six chunks, and its largest rendered model input was 799–1,130 tokens against the 2,400-token prefill cap. These results identify the six-chunk selection limit on the last three misses. The five branch failures and four fusion failures happened earlier. The relevance flags did not filter the benchmark's six-chunk selection.

## Every missing article

Full branch ranks are shown even when they exceed 24. A dash in the fused column means the article never entered the fused union. Ranks are one-based physical-chunk positions.

| Question | Missing article | BM25 | Granite | Fused before cutoff | Earliest loss and diagnosis |
| --- | ---: | ---: | ---: | ---: | --- |
| DEV-002-fr, definitions | 6 | 104 | 5 | 12 | **Final selection.** Dense search found the definitions. Both-channel results about duties and authority outranked them. |
| DEV-004-fr, favorable clause | 11 | 101 | 6 | 11 | **Final selection.** Dense found the general provision. The question uses forms such as “clause” and “favorable” while the article speaks of “dispositions plus favorables”. The source and query wording differ. |
| DEV-008-fr, strike replacement | 16 | 9 | 87 | 17 | **Fusion.** BM25 found the rule for fixed-term contracts. Article 496 on temporary staffing ranked first in BM25 and fourth in dense and won the fused ranking. |
| DEV-014-fr, written information at hiring | 24 | 244 | 32 | — | **First stage.** Lay terms such as “mon patron” and “remettre” differ from “l’employeur” and “communiquer par écrit” in Article 24. Both branches fell short. A wording probe recovered it. |
| DEV-050-fr, sanctions and hearing | 62 | 262 | 128 | — | **First stage.** Article 37 ranked first and explicitly refers to Article 62 for the third and fourth sanctions. The benchmark had no relation lookup to follow that link. |
| DEV-055-fr, base leave and increase | 231 | 36 | 13 | 23 | **Fusion.** Dense search found the base-leave rule. Payroll seniority and annual-leave administration articles competed for the same question. |
| DEV-055-fr, base leave and increase | 232 | 29 | 9 | 17 | **Fusion.** Dense found the additional leave provision, but the single-branch result fell one place outside the pool. |
| GPU-NEW-01-fr, dismissal indemnity | 52 | 27 | 12 | 20 | **Fusion.** The dense branch found the eligibility rule. Both-channel hits for the indemnity scale, seniority bonus and leave took earlier slots. |
| GPU-NEW-03-fr, suspension and hearing | 62 | 310 | 202 | — | **First stage.** Article 37 ranked first again. Same missing dependency as DEV-050. |
| GPU-NEW-06-fr, birth-leave payment and penalty | 278 | 4 | 31 | 13 | **Final selection.** BM25 found the penalty. It competed with pay and leave passages. Articles 269 and 270 reached the prompt. Article 278 references both, so a penalty query would need a verified reverse lookup from the governing provision. |
| GPU-NEW-10-fr, missing service duration | 52 | 361 | 23 | 43 | **Fusion.** The question implies dismissal indemnity without naming it. The first result, Article 351, addresses seniority bonuses. Adding the intended concept as a manual diagnostic recovered Article 52. |
| GPU-NEW-13-en, probation notice | 13 | 101 | 27 | — | **First stage.** The French lexical index had weak overlap and Granite fell just outside its limit. A French restatement moved the article to first in both channels. |
| GPU-NEW-17-en, bonus versus indemnity | 350 | 266 | 34 | — | **First stage.** Granite found Article 53 for indemnity but missed the bonus half. A French restatement put Articles 53 and 350 at fused ranks 1 and 4. |

## Mechanisms verified

**Agreement is stronger than either channel on its own.** The active retriever takes 24 chunks from each branch and adds reciprocal rank contributions with a constant of 60. Even a result at rank 24 in both branches scores about 0.02381, above the maximum of 0.01639 for a result at rank 1 in only one branch. Every missing article occurrence that entered fusion had only one branch vote. This explains how a strong dense result such as Article 6 at rank 5, or a strong lexical result such as Article 278 at rank 4, can still land outside the prompt.

**Lexical ranking is sensitive to language and exact word forms.** The active FTS query ORs the normalized words with no French stemming. SQLite removes diacritics and matches indexed tokens. In the original two English misses, both questions produced the same first eight BM25 article IDs. French paraphrases on the same index and encoder raised Article 13 to fused rank 1 and Article 350 to rank 4. In French, replacing lay wording with a more explicit hiring-disclosure question moved Article 24 from BM25 rank 244 and dense rank 32 to ranks 4 and 7, yielding fused rank 1. Further manual probes recovered Articles 11 and 52 at rank 1 when the question named the operative concepts. These are diagnostic edits made after reviewing the misses.

An isolated common-word removal replay kept the same embeddings, branch limits and RRF. It raised all-required coverage at top 16 from 64/73 to 66/73, but coverage at top six stayed 61/73 and macro Recall@6 stayed 87.90%. It changed individual ranks, including moving Article 52 from fused 20 to 9 for GPU-NEW-01-fr. Common words contribute to the problem, but removing them alone gave no aggregate top-six benefit.

**The runtime has no applicable link to complete those evidence sets.** The benchmark archive is the schema-1.1 compatibility projection, despite having L3 in its filename. It includes one dense vector per chunk and enriched FTS search text. It has zero relation records and its exact aliases are article-number forms. The richer offline dataset already records the explicit 37→62 reference and the 278→269 and 278→270 penalty links as development candidates. The second pattern needs reverse lookup driven by the question, since the penalty article points back to the rights articles. Those relation candidates are separate from the tested runtime pack.

**Article-level recall can conceal a missing clause.** DEV-039-fr was counted as an article hit. The main Article 105 chunk ranked fourth and reached the prompt, but its second chunk, the social-affairs item, was fused rank 25 and was absent. The benchmark groups chunks that are already in the candidate pool. It does not fetch missing sibling chunks. This is an additional span-level gap, separate from the 12 article-level misses.

## What the already-built richer search recovered

The benchmark archive's SQLite and dense vector payloads are byte-for-byte identical to the L3 compatibility export. The separate authenticated rich L3 pack contains 4,800 search vectors and 98 lexicon entries. The lexicon includes French, Arabic and Darija entries. The offline evaluator can apply article-level deduplication, add the summary and generated-question vectors, then apply lexicon expansion. Its top-six measurement counts ranked articles before prompt selection. It is a diagnostic contrast, since the benchmark's final limit counts physical chunks.

| Search variant | Article Recall@4 | All required in top six | All required in top 16 |
| --- | ---: | ---: | ---: |
| Benchmark projection | 85.62% | 61/73 | 64/73 |
| Offline, unit vectors only | 84.25% | 61/73 | 64/73 |
| Offline, add summary vectors | 84.70% | 62/73 | 64/73 |
| Offline, add question vectors | 84.93% | 61/73 | 64/73 |
| Offline, add L3 lexicon expansion | 85.84% | 62/73 | 66/73 |

The offline arms share the L3 FTS text. Summary vectors moved the birth-leave penalty from 13th to fourth, and the full L3 arm kept it fifth. L3's expansion of CDD moved Article 16 from 17th to fourth compared with the otherwise equivalent vector arm. Full L3 also pushed Article 105 outside the top six for DEV-039-fr. It still missed both English target articles and both hearing cases. Thus the richer assets can help individual misses, and the full offline arm recovered two of the 12 original misses at six while losing one earlier hit. This is a ranking comparison rather than a measured app prompt or answer result.

## Where a follow-up would isolate the remaining tradeoffs

Start with selective, source-bound completion for the explicit Article 37 hearing reference and a query-qualified penalty lookup. Measure those separately from query wording and ranking. For ranking, compare bounded ways to preserve a strong result from either branch and cover both parts of a compound request while holding the final chunk count fixed. For query wording, test French lay vocabulary and English-to-French retrieval bridging using frozen questions. Each change should be evaluated on fresh questions as well as the diagnosed cases.

The scope is a read-only host diagnosis of the frozen pack and selector, plus offline retrieval contrasts. Android behavior requires its own replay.

## Reproduction files

- `trace.py` and `rank-trace.json` contain the exact replay and every required chunk's measured rank.
- `pack-inventory.json` captures the hash, archive members, eligibility-independent inventory and search limits.
- `french-wording-probes.json` contains the French query wording controls. The English-question paraphrases are recorded in `rank-trace.json`.
- `layer_probe.py` and `layer-probe.json` contain the offline layer comparisons and projection byte-parity check.
