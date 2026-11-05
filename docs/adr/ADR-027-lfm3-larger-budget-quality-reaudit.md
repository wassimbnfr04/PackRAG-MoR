# ADR-027: Reassess LFM3 answer quality at the larger tested budget

2026-10-28. Owner explicitly requested testing answer quality again now that a
larger budget is available. Host-only diagnostic; no model download, Android test,
app/default change, corpus expansion or continuation of held architecture work.

Evaluate the original12developer questions: FR01/02/12/14/15/16 and NR02/04/11/12/
14/16. Each language has5supported (French includes partial requests) and1negative.
They are seen development cases, not independent/fresh evaluation. Source snapshots
have different article231age wording; review each against its own exact source.

LFM3 QAD-Q4_0, b11960 hostCPU8threads, official thinkingON, natural reasoning,
4096TOTAL emitted tokens,6144context,<=1024input; same sampler/seed/system/user
messages. No separately forced reasoning cap or output grammar. More output room
is tested without increasing evidence or adding hand-chosen context.

Rerun actual Granite retrieval, existing experimental focused admission and atomic
selection for ALL12questions and verify exact selected-source and message identity
against the original frozen actual-retrieval manifest BEFORE any new completion.
Question IDs/gold article labels never enter retrieval. If a context differs, stop
and explain rather than silently replacing sources to improve the answer.

Reuse immutable host4096FR12andNR14records from ADR-025, with record/capture hashes
and settings checked. They already used this same budget, model, runtime, sampler
and messages; no reason to regenerate them. Generate the remaining10once in a NEW
versioned ledger.11cases have2048thinkingON baselines; FR01is unpaired because the
initial2048final was lost by its recorder. No automatic retries, sampling sweep,
6144output tier or fresh-question promotion. Exactly10new completions maximum.

This is a diagnostic batch to quantify completeness and remaining defects, not a
dependent promotion gate; known prior semantic failures are not hidden or removed
from the cohort. Complete the frozen batch and report failures. No candidate can
be promoted from it or advance to fresh/Android acceptance after a material error.

Save each final-only capture BEFORE validation. Check actual emitted IDs, EOS,
truncation, native settings and source identities. Evaluate source-based correctness,
requested coverage, whole-answer conditions, citation support and citation FORMAT
separately. No expected answer-string matching or automatic semantic judge.
Missing information/unsupported handling and Arabic/French compliance are explicit.
An unfinished trace is not scored as a correct answer. Private reasoning is discarded.

Publish all12actual answers/unfinished outcomes with exact questions and selected
sources, phase/token/latency metadata,2kcomparison, explicit reused provenance,
assistant judgments and blank independent review sheet. Report what larger budgets
fix and fail to fix; do not call this legal expertise or an independent evaluation.
