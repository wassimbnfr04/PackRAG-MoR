# ADR-024: Isolated LFM3 completeness and Arabic host comparison

Date: 2026-10-28. Status: authorized research comparison, not product promotion.

The owner requested testing LFM3 first for the remaining completeness problem and
checking its advertised Arabic capability. This resumes only this host diagnostic;
general-chat/history work and other architecture changes remain held. No Android
change, final-pack authoring, publication or default model change is authorized.

Use official LiquidAI LFM3-1.7B QAD-Q4_0, revision and SHA in the experiment's
download-plan.json. The existing pinned llama.cpp source has no LFM3 implementation.
Use a separately stored official b11960 Windows CPU runtime for BOTH comparison
models; preserve the old runtime and all historical outputs. This controls the
runtime difference within the new comparison; comparison to older reports still
has runtime/sampler differences. Check actual loading and official-template parity.

Freeze twelve developer cases before inference: French FR01/02/12/14/15/16 and
MSA NR02/04/11/12/14/16. Each language has five supported questions (French includes
two partial requests) and one unsupported request. These are previously seen
development questions, not an independent or untouched test. Arabic evidence comes
from the existing Arabic development pack, not a translation of the French pack;
the two source snapshots have an explicitly different age boundary in article231.
Do not compare the languages as though their legal source content were identical.

Only questions enter actual Granite retrieval. Apply existing experimental focused
admission, declared dependency closure and atomic selection. The evaluator cannot
provide gold article IDs or passages to retrieval. Freeze the resulting complete
source bundle and messages for both generators. Replaying this real retrieved
context isolates generation; it is not an Android or full PackRAG.answer acceptance
test. Selection reuses prepare/PLAIN_FR_V2 transport, with an explicitly recorded
Arabic system-prompt override for Arabic. Do not label that override a product
Arabic profile. Retokenize for each model; never clip source text to fit a model.

Use thinking ON, native reasoning cap1024, total emitted cap2048, context3072,
prefill cap1024, CPU8threads, seed0, temperature0.1/top_k50/repeat_penalty1.1
(both vendors' current general recipe). Verify actual native parameter echoes and
emitted-token partitions. Do not force thinking OFF or test extra settings after
seeing results. Maximum24 completions: twelve LFM3, then twelve matched LFM2.
No automatic inference retries; transport download resumption is separate.

Publish every actual final answer with its question, selected source text, ranking,
selection, truncation, structural checks, quantities and costs. Review correctness,
requested-point completeness, conditions/exceptions and citation support separately;
do not match an expected answer string. A structural acceptance is not semantic
approval. Report supported partial answers and unsupported abstention separately.
If the result fails, preserve it rather than tune against this batch. Independent
evaluation and phone measurements would still be needed before promotion.
