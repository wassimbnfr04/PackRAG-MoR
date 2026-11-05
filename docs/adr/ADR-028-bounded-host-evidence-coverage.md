# ADR-028: Bounded host evidence coverage and dependency completion

Date: 2026-10-29. Status: owner-approved experimental host implementation;
not promoted to Android or release defaults. Preserve ADR-022 profiles unchanged.

The owner approved the detailed phone-conscious plan: one actual hybrid retrieval,
conservative question parts, at most two extra Granite embeddings against existing
candidate vectors, complete declared dependencies fetched by verified identity,
one LFM2.5 generation, unchanged French input/output budgets. No reranker, new model,
LLM decomposition, agent loop, final owner pack or publication is authorized.

Implement an explicitly opted-in `development-coverage-context-v1`. Extract up to
two explicit request spans, retaining the original question. Ambiguous conjunctions
fall back to the whole question and diagnostics say coverage is unverified. Part
scores rank the actual existing candidates; they do not establish relevance or
answer sufficiency. Existing exact/calibrated eligibility remains; UNCALI context
is allowed only in this warned development path, not called calibrated admission.

Reserve the highest scoring eligible root for each extracted part; deduplicate and
retain exact/admitted roots within the existing root bound3. Complete parent,
requires, authenticated annotation and known conflict companions. Fetch only from
the current verified snapshots, not a new semantic search. Bound closure at depth4
and32 visited chunks. Cycles terminate; unknown/ineligible requirements, unresolved
conflicts or changed roots reject. Preserve actual retrieval ranks and separately
identify directly fetched members. Never manufacture RRF/sparse/dense ranks.

Supply the selected roots and their companions as one mandatory selection union:
all fit or the existing INPUT_TOO_LONG state is returned before generation. Respect
the existing max4chunks, full prompt<=1024, context3072, emission<=2048 and native
reasoning<=1024. No silent budget increase or removal of requested parts.

Owner review requirements are binding:
- Manually read EVERY actual generated final against its actual retrieved/selected
  sources before assigning the experiment's acceptance or rejection judgment.
  Keep runtime contract states separate. Retain safe final-only rejected text;
  never persist hidden reasoning or reconstruct a missing/unfinished final.
- Trace defects through corpus, retrieval, admission, selection, prompt budgeting,
  generation and validation. On hallucination explain evidence and proposed fix to
  the owner BEFORE applying the fix. Do not continue an automatic tuning loop.
- Consult the owner before major further architecture/default/model/budget changes.
  This ADR implements the already approved plan, not open-ended authority.

Measurement: add Recall@4 explicitly alongside1/3/5, standard Precision@4
(denominator4; also report precision over available unique results), MRR, all-required coverage,
context precision/recall before and after actual token selection, unsupported
context admission, encoder calls, context tokens and host latency. Retrieval qrels
are source requirements, not target answer strings. Distinguish developer labels
from independent review and negatives from merely missing details in a topical
source. Do not pool incompatible corpora/languages as a single accuracy claim.

Gates: focused parser/dependency/budget contracts -> adjacent PackRAG integration
-> existing host regressions -> actual retrieval and native-tokenizer measurement
with ZERO native completions. Stop if complete coverage fails; report diagnosis
and proposed next fix before further changes. Only a passing context gate permits
a small separately frozen real-generation stage, one answer at a time with manual
source review. Phone promotion requires the later short physical gate.
