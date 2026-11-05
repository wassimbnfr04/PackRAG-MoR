# Improvement fork — current work

Original: `../PackRAG-M4-GitHub`. Working copy: this directory.
Source base: `7b3431c48fda6e88d8f2063d799c8203efe8b494` plus the preserved local
documentation edits and architecture-audit artifacts. Copy verification is in
`artifacts/improvement-fork/2026-10-27-0001/`.

## Dependency-ordered work

Current28October checkpoint: all1,512 host tests pass. Questions-only integrated
French pilot completed five native calls: broad failure followed by four focused
cases,4/4requested core correct and3/4strict whole-response adequacy. Remaining
FR12 qualifier omission stays open. FR14 layout-only false rejection is repaired by
versioned validation of the unchanged saved final, not new generation. Full details:
`FRENCH_INTEGRATED_RESULTS_2026-10-28.md`. No whole-project or Android acceptance.
Next independent product path is ADR-009 general/no-pack conversation and actual
bounded history, preserving the grounded skeleton and enabling honest model-only
controls. Fresh, unsupported, repair, Android and phone gates remain required.

1. **Developer import:** opt-in unsigned packs, honest trust labels, preparation
   command, format/security regressions, integrated synthetic runtime smoke,
   Android build and isolated Samsung import/reopen checks. Completed (ADR-016);
   28 focused host tests, 1,407 unique host regression cases across the main run and
   the sandbox-denied case retry, 101 Kotlin/JVM tests, one actual device test.
   One additional actual Granite/LFM host smoke passed on a fresh unsigned synthetic
   pack; no Android inference, visual file-picker or broad answer-quality acceptance.
2. **Admission/pack isolation:** repair top-candidate-only relevance and irrelevant
   candidate leakage; keep required qualification/conflict bundles intact. Add
   the architecture counterexamples as regressions before changing the default.
3. **Product contract:** general chat without packs, explicit grounded provenance,
   conversation history and separate retrieval/generation budgets (ADR-009).
4. **Answer usefulness:** source-based French and repair evaluation, compared
   with matched model-only controls. No promotion based on formatting acceptance.
5. **Android integration:** carry validated host behavior across, measure usable
   latency, and test lifecycle with the minimum necessary native/device checks.

Do not claim the whole architecture is repaired when milestone 1 passes. Keep the
original research outputs immutable. Final owner knowledge packs remain outside
this implementation task. The import feature remains; no catalog/download feature
is being added following the owner's latest direction.

Latest language decision: the owner has collected French Labour Code material and
does not require MSA. Next source check/evaluation uses that material after its
file location is confirmed. Earlier translated French results and MSA failure
diagnostics remain unchanged. Do not continue Arabic optimization or assume that
switching language fixes admission, source fidelity, history or phone latency.
