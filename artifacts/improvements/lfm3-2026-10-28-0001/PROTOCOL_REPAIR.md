# Recorder/API repair, before continuing the batch

The first native LFM3 FR01 completion returned. The recorder then raised because
generation_settings omitted reasoning_budget_tokens. The final had not yet been
persisted, so that answer is UNAVAILABLE and UNSCORABLE; do not reconstruct it or
claim it passed. This was a preventable harness failure, not a demonstrated model
failure. The initial request remains in native-calls.jsonl and its source capsule
and error log remain untouched.

Pinned b11960 source was fetched into runtime-api-audit. server-schema.cpp
354–397 reads the original budget/start/end/message fields and tokenizes them;
server-task.cpp's settings serializer omits reasoning-budget fields. Other sampler
settings remain echoed. Repair: retain a privacy-filtered final capture BEFORE
checking guards; require the actual settings that are serialized; retain actual
emitted-token partition bounds. Add one native zero-budget/one-token control to
establish that the sampler is armed. Do not save private reasoning or full raw
responses. Do not claim that naturally short reasoning alone proves cap enforcement.

To retain the original maximum24-completion allocation WITHOUT regenerating FR01,
exclude FR01 from BOTH scorable model batches. Keep the exact original cases file
and evidence unchanged in freeze-0002; the selection is not rerun or retuned. The
final paired denominator is eleven: French four supported + one unsupported;
Arabic five supported + one unsupported. Total requests: initial unscorable1,
budget control1, remaining LFM3 eleven, matched LFM2 eleven =24. This is a smaller
development comparison and must be reported as such. No automatic retry or new
prompt/sampler setting is introduced.

The original 61 focused and1522 full tests passed before native inference; the
recorder compatibility gap was not covered by their mocked response. Add explicit
missing-budget-echo and pre-guard final-retention tests and rerun the affected gate.
