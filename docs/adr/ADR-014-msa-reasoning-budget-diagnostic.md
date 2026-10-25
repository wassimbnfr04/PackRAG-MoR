# ADR-014: paired MSA-only reasoning-budget diagnostic

25 October2026. Experimental host diagnosis, not product/default promotion.
Owner clarified that MSA input/output is required and Darija is outside scope,
then authorized proceeding with MSA-only evaluation with adequate reasoning.

Run the existing10frozen MSA DEVELOPMENT questions in one batch with256versus
1024reasoning budgets, identical Arabic instructions/plain passages per pair,
same GGUF/template/native binary, greedy sampler and seed. Maximum20new native
completion requests; prior16remain immutable and count toward38(total<=36).
No comparison model, sampling change, Android, corpus expansion or publication.

The former1536total limit would leave only about512final tokens after1024
reasoning tokens. For this explicitly diagnostic profile, use a common2048total
ceiling in BOTHconditions. Keep pinned server context3072 and evidence1200/four
chunks; preflight the actual rendered input<=1024, so2048output always fits.
At least1020tokens remain after the high cap plus UTF-8/closing allowance. Log
actual reasoning, final, forced/natural close classification and final truncation.
This measures a reasoning allocation change under the same2048total ceiling,
not unlimited thinking or phone readiness. Old1536profiles stay unchanged.

Before generation, run the current Granite/retrieval/admission/selection once per
question and freeze its full canonical passages, diagnostics and both tokenized
prompts. Required-article review metadata NEVER chooses model input. Verify signed
companion completeness without presenting bundle indirection to the model.
Record any missing/blocked supported evidence separately from generator errors.
For empty admitted evidence, a labeled generator-abstention probe may still run;
the normal product would stop before generation. Do not call that an end-to-end
product answer or silently override admission with gold/reference passages.

All20prompts/settings are frozen before inspecting any output; paired order is
balanced across cases. No interim tuning, recursive retry or model judge.
Diagnostics are NEVER automatically product accepted. Preserve final-only text,
sources, native call telemetry and a blank independent-review sheet. Review
correctness, completeness, qualification preservation and citation support
separately, against sources rather than target answer strings. Report8supported
(including2partial) and2unsupported, retrieval/admission results and limitations.
These familiar-source development questions are not an independent heldout test.
