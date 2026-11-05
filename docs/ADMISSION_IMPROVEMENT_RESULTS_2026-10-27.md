# Focused admission results — 27 October 2026

`candidate-admission-v2` fixes the reproduced qualifying-second-candidate and
irrelevant-pool rendering problems in the host path. Android software/build gates
pass; physical parity remains pending because the Samsung disconnected during
installation and subsequent ADB inventories were empty. No device speed is claimed.

## Changes

- Evaluate every candidate using its own existing thresholds, instead of checking
  only the first non-exact candidate. This changes admitted populations and needs
  new precision measurements; old calibration does not automatically transfer.
- Render only positively admitted evidence and transitive declared conflict
  companions. Preserve each companion's original relevance flag.
- Reject missing required evidence and unresolved admitted conflicts; unrelated
  unused candidates cannot impose a missing-translation or conflict requirement.
- Keep the legacy callable path reproducible. The improvement development app
  explicitly selects V2 and exposes the admission profile in diagnostics.

No threshold was lowered, embedding changed, model trained or final owner pack
authored. Parent completion beyond declared conflict requirements, omitted companion
recovery and mixed M5b/legacy schema/language capability remain incomplete. This
does not yet prove source-complete selection for every unannotated procedure.

## Verification

156 focused host tests passed, followed by 21 expanded admission/conflict cases.
All 1,428 host regressions passed. All 103 Kotlin/JVM tests passed. Offline product
and instrumentation APK builds passed. Shared fixed gate/closure vectors include
order changes, multiple qualifying candidates, uncalibrated rejection, cyclic and
missing companion relationships. Integration uses real pack validation/SQLite and
explicitly synthetic generators for the counterexamples.

Two additional actual Granite/LFM host completions used a new synthetic test pack:

| Configuration | Observed result | Selected chunks | Actual prompt tokens | Answer-path host wall |
|---|---|---:|---:|---:|
| Legacy, English pack | Correct cited inspection prerequisite | 2, including irrelevant gardening | 459 | 12.002 s |
| Legacy, English plus unrelated Arabic pack | `NO_ELIGIBLE_GENERATOR_REPRESENTATION`; no generation | 0 | Not generated | 0.021 s |
| Focused, same mixed pack set | Correct cited inspection prerequisite | 1 relevant chunk | 426 | 8.700 s |

Question: “How do I inspect Cobalt-Q?” Actual accepted answers quote “Disconnect
Cobalt-Q power before inspection. [S1]”. This is one synthetic integration case.
Prompt reduction is observed; the one-run wall-time difference is not a controlled
speed claim and cannot be extrapolated to the phone.

Evidence: `artifacts/improvements/i2-2026-10-27-0001/`. The native runner initially
looked up a nonexistent top-level prefill field in its summary; the actual prompt
counts above come from saved native `timings.generation.prompt_n` (and token_budget).
Historical summary fields remain unchanged. Future runner summaries use the correct
field. Similarly, the legacy scope diagnostic initially called all non-relevant
included candidates companions; future results distinguish `legacy_unadmitted`.
The completed native code was preserved before these diagnostic-only corrections.

## Next demonstrated bottleneck

The small actual-embedding probes ranked the correct passage first for two natural
questions, yet neither was admitted because the packs were UNCALI and lacked an
exact alias. That separates retrieval success from an admission failure. A tiny
three-chunk probe is not a useful scale/recall benchmark. Next measure natural MSA
questions, out-of-topic and in-topic unsupported questions on a frozen development
fixture before changing that gate. Do not simply admit all hits and call it improved
answerability. Generator source faithfulness is an independent remaining problem.
