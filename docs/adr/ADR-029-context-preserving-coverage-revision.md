# ADR-029: Owner-approved context-preserving coverage revision

Date:2026-10-29. Status: approved bounded experiment, not promotion.

The owner approved the three documented repairs after asking for and receiving
a plain explanation: preserve the original question in per-part embedding inputs,
avoid splitting shared-object actions, and test a bounded two-group fallback for
explicit compound requests. ADR-028's first gate failed FX04/RX04 and exposed RX02
over-splitting. Preserve its v1 profile and all previous experiment outputs.

Add `development-coverage-context-v2`, explicitly opted-in host only. Reuse the
unchanged dependency/mandatory-budget machinery, original hybrid candidate pool,
LFM2.5 tokenizer/template and fixed French input/output limits. Scope-preserving
part inputs concatenate the original question and the exact focus span: question
text only, no generated rewrite, inferred subject, corpus text or gold labels.
At most two extra Granite encodings. Shared-object action conjunctions alone no
longer start a new part. Explicit separate-topic cues with no safe split allocate
up to two distinct declared parent/source groups in actual whole-query fused order.
No new cosine cutoff, weighting constant, model, reranker or unbounded search.

This remains heuristic. Context concatenation may still favor the first topic;
fallback may admit an irrelevant second group. Neither defines answerability.
Freeze eight new developer-labeled law/repair questions before measuring scores;
use all39 earlier French/repair questions as seen regression cases. No independent
accuracy or repair-generalization claim. Record negative context admission and
single-procedure contamination, not only supported-source recall.

Validation order: relevant unit/contracts and adjacent integration, existing host
regressions, then actual retrieval and pinned native-tokenizer measurement with
completion requests forbidden. Compare old focus, frozen coverage-v1, and v2 at
the same final token limits. Report Recall@4/Precision@4/MRR/nDCG/all-required
coverage before/after budgeting, context precision, encoder calls and host time.
Any required-source omission fails the context gate. Source coverage does not
establish safe admission or semantic answer correctness.

Native answer generation, Android changes and model/default/budget promotion remain
disabled in this authorization even if the context gate passes. Discuss any new
defect and proposed fix before applying another policy change. Every future real
answer needs manual source review, with runtime rejection separate from semantic
judgment; no hidden reasoning or predetermined-answer-string acceptance.
