# Owner-requested LFM3 thinking-off contrast

The owner explicitly requested disabling thinking on LFM3 during the running
natural-thinking batch. Finish that batch without killing a completion. Do not
alter its protected source or its frozen questions/evidence.

Use Liquid's UNEDITED official template with enable_thinking=False, native server
--reasoning off, and verify exact server/Jinja parity and the official resulting
<think></think> assistant prefix. This is the documented model interface, not an
invented zero-budget mechanism. Actual emitted output must still be checked for
reopened reasoning/control tokens and reviewed for analysis leakage. The model
card warns that disabling thinking can be inconsistent; do not claim the flag
guarantees compliance.

Same model GGUF, runtime, actual retrieved evidence, system/user message bytes,
sampler, seed, context and2048TOTAL output ceiling as the natural-thinking run.
Only thinking mode/template prefix changes; no source clipping or new context.
An added closing-prefix token is included in actual prefill accounting.

Freeze eight thinking-off cases: FR12/FR14 (the two French partial/completeness
cases) and all six Arabic cases NR02/04/11/12/14/16. They are seen diagnostic cases,
not a new independent test. Then run three LFM2 natural-thinking controls on
FR12/FR14/NR02. The smaller matched control allocation avoids spending eleven
baseline calls when the immediate question is whether disabling LFM3 thinking
improves the actual answers. Do not claim a fully paired eleven-case comparison.

Total ceiling remains24requests: unscorable initial1 + failed probe1 + LFM3
natural11 + LFM3off8 + LFM2controls3. This changes the original allocation, not its
ceiling, and is recorded before the first thinking-off completion. Compare LFM3
thinking modes on the eight shared cases. Compare model/profile behavior on the
three matched control cases, with the mode difference explicit. Publish every
actual final with its real sources. Source-based correctness, qualifiers,
completeness and citations remain separate; structural acceptance proves none of
the semantic judgments. No default/app change or automatic promotion.
