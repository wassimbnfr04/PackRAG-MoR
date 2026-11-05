# Final pre-quality protocol: natural reasoning, bounded total output

The zero-budget/one-token native control FAILED. The serialized generation_prompt
is empty despite the request supplying <think>. Pinned server-schema.cpp reads the
budget tags but has no generation_prompt field handler; sampling.cpp uses that
prefix to initialize its reasoning budget sampler. The current raw endpoint thus
does not establish the old runtime's armed budget behavior. Do not silently treat
the requested1024 cap as applied. No semantic answer was inspected to make this
decision; the first FR01 final was lost by the recorder and is unscorable.

Rather than patch/build a new runtime or force thinking OFF, the paired comparison
uses NATURAL UNCAPPPED REASONING with a HARD2048TOTAL emitted-token ceiling.
Reasoning is still enabled by each official template. No grammar or reasoning-
budget/start/end/generation_prompt fields are submitted. Both models use exactly
this policy, identical retrieved source bundles/messages, seed/sampler and runtime.
Input remains<=1024 and total context3072. An unfinished reasoning/answer at the
2048 total cap is a failed completion. Require a natural closing delimiter and EOS
for a completed final. Actual token partitions and total limits remain checked.

This change removes forced reasoning interruption as a cause within this comparison,
but it does NOT isolate whether1024 is enough under a working cap. It is a host
model/profile comparison, not a production budget mechanism repair or app change.
The original frozen cases, source selection and review criteria stay unchanged.

Final allocation remains24: one unscorable FR01 attempt, one failed single-token
control, eleven LFM3 trials, eleven matched LFM2 trials. Do not regenerate FR01 or
add a sampling sweep. Do not report12scorable pairs. All native/parser failures,
source capsules, prior manifests and logs remain preserved. freeze-0003 records
this final protocol before the first scorable quality answer.
