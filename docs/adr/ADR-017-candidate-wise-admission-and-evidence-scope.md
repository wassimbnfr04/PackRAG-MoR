# ADR-017: Candidate-wise admission and focused evidence scope

Date: 2026-10-27. Status: implementation/measurement in progress.

## Problem and intended benefit

The legacy gate examines only the first non-exact candidate. Legacy prompt
preparation then renders every candidate if any one qualifies. Reproduced results:
a qualifying second candidate is missed, an irrelevant literal passage can be
accepted, and an unrelated missing translation blocks a valid question. These are
pipeline defects independent of the generator's MSA qualifier errors.

## Decision

Introduce explicit `candidate-admission-v2` behavior in the improvement development
app and host evaluation path. Preserve the legacy callable path and frozen outputs.
V2 evaluates every candidate against its own existing calibration thresholds.
Uncalibrated candidates still require an exact identifier; no threshold is lowered.
Ranks, source identities and retrieval scores remain unchanged.

Only positively admitted roots and the transitive closure of their explicitly
declared conflict companions enter representation selection and prompting. Required
companions do not become independently relevant. Missing companions and unresolved
conflicts involving admitted evidence still reject. Irrelevant candidate-pool
conflicts and missing translations no longer poison a valid unrelated answer.
No new semantic roles or guessed qualifications are introduced by this scope step.

Candidate-wise admission changes the population admitted by old thresholds. Its
new calibration/precision cannot be assumed from the old top-candidate calibration.
Measure it and keep the profile explicitly developmental until supported. Format
acceptance still does not prove that an explanation follows from evidence.

## Gates

1. Shared Python/Kotlin gate and closure vectors: qualifying lower candidate,
   order changes, uncalibrated negatives, complete/cyclic/missing companions.
2. Signed/unsigned actual-format host integration: irrelevant passage excluded,
   unrelated Arabic rendering failure isolated, admitted unresolved/missing-required
   evidence still blocks, original baseline contracts remain reproducible.
3. Actual pinned Granite/LFM host smoke comparing the recorded failure with the
   focused path. Save questions, sources, final answers and actual token/latency data.
4. Relevant regression suite and Android build; short device SQLite/retrieval/prompt
   parity check. Phone inference performance is measured separately, not inferred.

Current scope does not claim heterogeneous M5b/legacy schemas now compose, nor that
required members missing from the retrieval pool are fetched automatically. Those
limitations remain explicit tasks. The objective remains better answers, useful
retrieval and practical phone performance, with domain-neutral test packs.
