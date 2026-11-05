# Retrieval and evidence-selection assessment, 28 October 2026

The owner's concern is substantiated: the experimental fixed relative dense-score
filter is not a demonstrated general solution for knowledge packs. New compound
questions expose required evidence being discarded AFTER successful retrieval.
This applies to both law and repair. Keep LFM2.5 provisionally for French, but do
not interpret four earlier focused generation successes as broad RAG acceptance.

No product code, model, prompt, runtime pin, pack, threshold or Android setting was
changed in this assessment. No generator or phone calls were made. Broader app and
no-pack/history implementation remains held. The only additions are an audit
script, new versioned measurements and documentation.

## What was run

`scripts/retrieval_scope_audit.py` measured 57 questions against existing packs:

- 18 existing French questions on nine whole articles, 12 supported and six
  unsupported; four new compound French development probes.
- 18 existing MSA questions on nine articles/11 chunks, 12 supported and six
  unsupported. This is an audit of existing evidence, not renewed Arabic tuning.
- 12 existing English repair questions, eight supported and four unsupported;
  five new development probes: two without exact device aliases and three
  requesting both existing repair documents.

The new questions and required-source judgments were frozen before querying.
They are developer-authored diagnostic challenges, not independent or held-out
evaluation. No expected answer string or gold passage was supplied to retrieval.
Labels are used only for reporting after the actual retrieved context exists.

Every question used the actual pinned CPU Granite encoder and actual SQLite
FTS/dense/RRF retrieval. French and repair use the current candidate-wise mobile
retriever; MSA uses the current Arabic retrieval policy. Pack verification and
source text remain unchanged. All 36 earlier law rankings reproduced exactly;
all their dense scores matched within 0.00001. Repair rankings were measured
fresh, without claiming parity to an earlier native run.

We compared the raw ranked pool and three existing context-admission paths:
candidate-wise V2, development ranked-three, and development focused margin0.025.
All apply their existing behavior unchanged; the latter two share generic
companion closure. The 0.025 margin applies to UNCALI candidates, not calibrated
Arabic candidates. No new candidate is injected or labeled relevant from gold.

**These measurements end before final token-budget selection and generation.**
They establish what context remains available to the prompt builder. They do not
establish that all those passages fit the final prompt, that an answer would be
accepted, or that the model would use them correctly.

## Main results

The table counts questions with ALL labeled required evidence present, rather
than questions with merely one relevant hit. Each denominator contains supported
questions only. Unsupported handling is reported separately below.

| Cohort | Complete at raw top1 | Complete at raw top3 | Complete after focused admission |
|---|---:|---:|---:|
| Existing French supported | 12/12 | 12/12 | 12/12 |
| New compound French | 0/4 | 4/4 | 1/4 |
| Existing MSA supported | 8/12 | 12/12 | 9/12 |
| Existing repair supported | 8/8 | 8/8 | 8/8 |
| New repair without exact aliases, single topic | 2/2 | 2/2 | 2/2 |
| New compound repair | 0/3 | 3/3 | 2/3 |

The ranked-three development path retains complete evidence for all four new
compound French and all five new repair probes BEFORE token budgeting. That is
an ablation result, not a recommendation to pass three arbitrary chunks to every
answer: an earlier native French answer already mixed an unrelated annual-leave
rule into a maternity explanation under that path.

### Concrete losses attributable to the focus filter

- FX01 asks for agricultural/nonagricultural annual hours AND weekly rest.
  Raw top2: articles205 and184. Dense scores:205=0.879107,184=0.922807.
  Focus retains184 only, discarding205 even though205 is first in fused order.
- FX02 asks about maternity leave AND breastfeeding breaks after return.
  Raw top2:161 and152. Scores:161=0.932418,152=0.865655.
  Focus retains161 only; the maternity entitlement is lost.
- FX03 asks about CDI probation duration/renewal AND notice for ending probation.
  Raw top2:13 and14. Scores:13=0.929786,14=0.894409.
  Focus retains13 only, losing the durations and renewal rule in14.
- RX03 asks for two separate documented maintenance guides: portable-computer
  fan cleaning and cycle inner-tube replacement. Both documents are in raw top2.
  Scores:fan=0.867514,tube=0.836859. Focus retains only the fan document.

These are **selection losses, not missing retrieval hits or observed generator
errors**. There was no generator call. RX04 retains both documents when their
scores happen to be close. RX05 retains both when exact aliases independently
admit them. Thus focus is not hardcoded to one passage, but broader questions
can lose an entire requested topic because its score differs from another topic.

## Additional weaknesses and limits

1. The earlier French positives each label ONE whole article as answer-bearing.
   FR14 additionally labels231 as topical context and232 as required. Perfect
   Recall@1 on those cases does not validate multi-article completeness. Article184
   mentions exceptions189/190/192 that are absent from the small corpus; these
   labels do not certify the complete content of those exceptions.
2. Each repair guide is ONE compact agent-authored digest stored as ONE chunk.
   All eight older supported repair questions contain a declared exact alias
   (`Framework Laptop 12`, `bicycle` or `bike`). This does not measure finding
   prerequisites, warnings and reassembly spread through a real manual. The two
   new alias-free single-topic questions rank correctly, but on only two chunks.
3. Candidate-wise V2 admits none of the 12 original French supported questions:
   UNCALI natural questions still fail that gate. Development context bypasses
   this deliberately; it is not measured production calibration. In the Arabic
   pack, NR03/NR06 are rejected by existing admission and NR15 retains a231 while
   losing the required a232. The UNCALI margin does not explain these Arabic
   failures; both development profiles retain the existing calibrated behavior.
4. Focus admits context for all six unsupported French questions and all four
   unsupported repair questions, including the wrong laptop and an unrelated
   router-password question. A relative margin has no absolute rejection floor:
   even the best irrelevant chunk qualifies. This is NOT evidence that a wrong
   answer was generated or accepted; relevance and answer sufficiency differ.
   Source-based missing torque/pressure questions may appropriately receive their
   topical source to identify the absence of that specification.
5. `development_context()` follows declared parent/requires/annotation/conflict
   relationships only inside the existing retrieved pool. It does NOT fetch a
   missing companion from the verified database. Known missing companions reject;
   absent/undeclared relationships can leave essential context absent unnoticed.
6. Root cap3, final chunk cap4 and the plain profile's prefill cap1024 can further
   restrict broad questions. This audit does not measure their downstream losses.
   No large-corpus, cross-pack competition, fragmented-guide or phone-speed
   conclusion follows from these tiny fixtures.

## Engineering direction supported by this assessment

Do not promote the fixed relative score filter as the general retrieval policy.
Preserve it for reproducing historical experiments. Keep hybrid candidate
retrieval, and evaluate a generic selection path that covers the requested
subtopics while excluding unrelated material. A fixed top1 or top3 is not a
complete answer to that problem.

Pack structure should identify parent sections/procedures, ordered steps,
applicability, required qualifications and verified dependency links. The runtime
should fetch the required companions by identity from the verified pack, with
bounded expansion and explicit handling when a complete bundle exceeds budget.
Do not invent legal or repair semantics from proximity, headings or role tags.
Explicit cross-references alone do not prove a mandatory dependency.

For questions requiring unrelated sources, declared dependencies alone cannot
solve the problem: the question asks for two independent topics. Evaluate
question-part coverage and relevance ranking before choosing an implementation
such as bounded query decomposition or a reranker. Any added model call, model
asset, threshold or architecture revision requires its own measured justification;
none was introduced here. Evaluate device/applicability mismatch and genuine
out-of-topic negatives separately from missing details within a relevant source.

The next retrieval gate should measure required-evidence Recall@K, all-required
coverage before/after admission AND final token selection, context precision,
negative handling, context token cost and host latency. Include compound questions,
fragmented procedures, condition/exception dependencies and distractors, then use
independent relevance/source judgments for a final claim of general quality.
Only after context coverage passes should a small LFM2.5 end-to-end batch test
whether improved context yields complete supported answers. Answer quality is
still a separate acceptance gate.

Related research supports testing both completeness and context use, without
proving any particular fix for our model: [IRCoT](https://aclanthology.org/2023.acl-long.557/)
demonstrates limitations of one-step retrieval for multi-step questions;
[Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) demonstrates that
availability and positioning of relevant information affect model performance.
This assessment does not adopt their architectures or infer PackRAG performance
from their reported scores.

## Reproduction and validation

Successful evidence directory:
`artifacts/improvements/retrieval-scope-2026-10-28-0002/`.
`frozen-before-retrieval.json` contains all57 questions, labels and protected input
hashes. `records.json` contains every actual ranked source text, score, flag,
selected context and missing identity. `summary.json` has per-cohort metrics.
`source-capsule/` preserves the exact harness, product source/config and pack
inputs; all protected files were verified unchanged at the end.

From this project directory, run in a NEW output directory:

```powershell
& '..\.venv-pack\Scripts\python.exe' -B -X utf8 -m scripts.retrieval_scope_audit --out 'artifacts/improvements/retrieval-scope-rerun-0001'
```

The first attempt0001 failed before querying because the sandbox temporary pack
snapshot path was unwritable. Its freeze is retained. Attempt0002 uses an explicit
workspace temporary directory; no verification rule was weakened. No source
ranking was observed or used to alter the frozen questions/labels between attempts.

22 existing retrieval-measurement/development-context contracts passed; JUnit is
`contracts.xml`. The audit's own checks also verified57 unique records,36 historical
ranking/score reproductions and unchanged protected input hashes. Those software
passes do not override the measured compound-evidence failures. A full1540-test
rerun was unnecessary because product code did not change; the earlier1540 result
belongs to its existing recorded source scope.

Single-run host medians (encoder already loaded): French embedding25.19ms and
retrieval4.71ms; MSA28.25ms/23.06ms; repair20.36ms/1.93ms. These tiny-pack timings
exclude model loading, final prompt building and generation, and imply no phone
or scaling performance. Total generated answer tokens:0.
