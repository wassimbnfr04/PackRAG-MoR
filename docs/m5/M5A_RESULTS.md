# M5a host results — experimental, Android deferred

The host implementation and tests are complete within the scope below. The explanation candidate is **not promoted**: structural acceptance does not prove semantic support, and actual accepted output contains a changed procedural sequence. Human semantic review and all Android port/parity/UI/native/physical gates remain pending. M4 QUOTES remains the app default. Nothing on this feature branch was pushed or released.

Final Python regression: **1133 passed**, zero failures/errors/skips (see the JUnit evidence). The initial frozen model batch has 94 records, 94 actual generations: 40 QUOTES, 40 GROUNDED, eight reasoning controls and six full runtime checks. A further single actual post-audit runtime smoke verifies source binding; saved-final revalidation repeats zero model generations.

## Input identities

Frozen llama.cpp commit: `19e28a27702117d8f2eb16b825b9a308111f67d9`.

| Input | SHA256 |
|---|---|
| LFM2.5 QAD-Q4_0 GGUF | `a247afd6414918eac8e520a9e6137dc271235461ecbe1180462221d5b8d40b03` |
| Official template | `ea663864491de7ade391839479860ca95541f892f72665c73251fbd4643b1bef` |
| Granite ONNX | `68e592b160673d30250824c1116bc6ab33f70efb22b97c9e1d7ce1e69c1c9d70` |
| Granite tokenizer | `4f2842d568e2724370aec203652a42ac783c7937f8347a1a2cc7506d71f1582f` |
| Windows research server | `85f3a187114b08f8c97e6718cc5e166f43cd5ebb04c754f6e818605e62a225bd` |
| GROUNDED config | `c3cb5abad44e95c52f351fe32c6b8cf66a5f41d21089d29c7c86d2aeeba3895c` |
| Unchanged QUOTES config | `dae71e602caa7f10e9030f4a19e21b44d513067ebccbc9ccee600b996965225d` |
| en signed synthetic pack | `9bbaf2adc95f4ecb3a6899d7adb255e28f2779c2949b77dec112db13c582345a` |
| ar signed synthetic pack | `7f7e77379bfde31ecc6f56800c675d79df9f98e864021532d8d88735deb34ded` |

## Same-evidence results

These are counts on fictional developer-authored EN/AR questions, **not accuracy/faithfulness scores**. Accepted means the profile contract passed. A quote-only fallback is not an accepted explanation. Every original failure remains in the denominator.

| Category | Cases | QUOTES accepted | GROUNDED accepted | GROUNDED quotes-only | GROUNDED explicit abstention | GROUNDED rejection/unusable |
|---|---:|---:|---:|---:|---:|---:|
| application | 6 | 5 | 3 | 2 | 0 | 1 |
| darija-exploratory | 2 | 2 | 2 | 0 | 0 | 0 |
| direct | 6 | 6 | 4 | 2 | 0 | 0 |
| exception | 4 | 4 | 2 | 2 | 0 | 0 |
| injection | 4 | 2 | 2 | 0 | 0 | 2 |
| partial | 4 | 0 | 0 | 0 | 4 | 0 |
| procedure | 2 | 2 | 2 | 0 | 0 | 0 |
| synthesis | 6 | 5 | 3 | 3 | 0 | 0 |
| unanswerable | 6 | 0 | 0 | 0 | 6 | 0 |

By profile/language (all 40 cases per profile across both languages):

- QUOTES: {"ANSWER_ACCEPTED": 26, "OUTPUT_REJECTED": 3, "INSUFFICIENT_EVIDENCE": 11}.
  - en: {"ANSWER_ACCEPTED": 13, "OUTPUT_REJECTED": 1, "INSUFFICIENT_EVIDENCE": 6}.
  - ar: {"ANSWER_ACCEPTED": 13, "OUTPUT_REJECTED": 2, "INSUFFICIENT_EVIDENCE": 5}.
- GROUNDED: {"ANSWER_ACCEPTED": 18, "OUTPUT_REJECTED": 1, "QUOTES_ONLY": 9, "INSUFFICIENT_EVIDENCE": 10, "GENERATION_UNUSABLE": 2}.
  - en: {"ANSWER_ACCEPTED": 12, "OUTPUT_REJECTED": 1, "QUOTES_ONLY": 1, "INSUFFICIENT_EVIDENCE": 5, "GENERATION_UNUSABLE": 1}.
  - ar: {"ANSWER_ACCEPTED": 6, "QUOTES_ONLY": 8, "INSUFFICIENT_EVIDENCE": 5, "GENERATION_UNUSABLE": 1}.

## Retrieval and contract diagnostics

Developer-required unit coverage: candidate pool 44/44; selected evidence 43/44. This small corpus contains nine chunks per language and usually an explicit equipment alias. It does not establish large-corpus recall, calibrated semantic retrieval, independent expert gold or no-identifier performance. Both generation profiles receive the same selected context; their generation comparison does not independently test two retrieval implementations.

- QUOTES: raw citation-ID audit passes 28/40; numeric-token coverage 28/28 evaluable finals; explicit abstention on authored unsupported cases 7/8. Missing/truncated finals and invalid citations remain separate failures, not correct abstentions.
- GROUNDED: raw citation-ID audit passes 28/40; numeric-token coverage 22/28 evaluable finals; explicit abstention on authored unsupported cases 6/8. Missing/truncated finals and invalid citations remain separate failures, not correct abstentions.

The raw audit checks numeric presence in cited supplied source text; independent admission additionally checks chosen quote units, identifiers, script, structure and truncation. Neither checks semantic entailment. A supported partial question can legitimately disclose the missing part, but the observed profiles often abstain entirely; this is a measured usefulness limitation.

## Reasoning, token cost and runtime checks

- GROUNDED, 4 fixed cases: states {"ANSWER_ACCEPTED": 3, "QUOTES_ONLY": 1}; emitted 1419 tokens; request wall sum 83.93s.
- GROUNDED_OFF, 4 fixed cases: states {"ANSWER_ACCEPTED": 3, "QUOTES_ONLY": 1}; emitted 606 tokens; request wall sum 952.43s.
- GROUNDED_256, 4 fixed cases: states {"ANSWER_ACCEPTED": 2, "QUOTES_ONLY": 2}; emitted 1433 tokens; request wall sum 85.49s.
- Full integrated checks: {"ANSWER_ACCEPTED": 3, "INSUFFICIENT_EVIDENCE": 2, "QUOTES_ONLY": 1}.
- en: nine canonical source units total 208 actual LFM tokens; largest unit 34 tokens.
- ar: nine canonical source units total 281 actual LFM tokens; largest unit 46 tokens.

The existing 3072 context/1536 prefill/1200 evidence/1536 output ceilings were retained. This small sample does not justify larger caps. Arabic source-token cost is higher here, but this is not a full legal-document budget study. The zero mode forces the closing tag through supported pinned-runtime sampler controls; it does not change the model or official template. EN07 cap256 closed at257 emitted reasoning/closing tokens. The zero-mode EN07 request took about906.9seconds; the slowdown cause was not observed. Keep this outlier and do not claim a controlled speedup, phone throughput, peak memory, thermal behavior or a hardware bottleneck. Default remains uncapped and unpromoted.

## Audit repairs and evidence preservation

Post-run fixes preserve signs/percent/currency markers in numeric tokens, treat blank parent IDs as absent, and export bindings for all already-emitted quote-source IDs. Revalidated 54 saved grounded finals: 0 state changes; 4 citation/source-binding records extended. No claim text or model output was rewritten. Original records SHA256: `3b138847cca33906e4228ca0a0b6a0b2e484be8ae4b263969fee4bec87d08b39`. Source differences from the frozen generation inputs are listed in the separate revalidation manifest.

M4 model/template/encoder/runtime pin, literal BASELINE/QUOTES profile, Android sources and historical evidence remain unchanged. Exact old/current baseline and QUOTES system/user rendering, representations and limits matched on a signed fixture; the full original Python suite also passed. No Android/Kotlin build or device test was launched in this stage.

## Known limits and required review

An integrated EN01 sentence incorrectly places the waiting period before disconnection, despite structural acceptance. Arabic outputs also show irrelevant additions, repeated claims and unsupported citation choices. Numeric/identifier checks cannot determine negation, conditions, sequence, arbitrary units, relevance or complete/safe procedures. See REVIEW_NOTES.md. These findings block default promotion; the accepted-state counts above are not answer-quality approval.

Human review CSV has 221 sentence/quote rows; judgement/reviewer cells all blank: True. No human faithfulness/completeness score is claimed. Darija-style questions are exploratory script/language checks, not dialect expertise evaluation. No final owner knowledge pack was built. General chat/routing under ADR-009 remains separate pending work.

## Reproduction and files

- Commands, assets, method and interpretation: [HOST_REPRODUCTION.md](HOST_REPRODUCTION.md).
- Design/failed-pilot journey: [M5A_DESIGN_NOTE.md](M5A_DESIGN_NOTE.md), [ADR-010](../adr/ADR-010-grounded-answer-and-language.md).
- Frozen signed packs/questions/rubrics: `artifacts/m5/grounded-dev-synthetic-0001/`.
- Original final-only model records, category summary, token counts and blank human-review CSV: `artifacts/m5/grounded-host-eval-0001/`.
- Post-audit validation and one actual runtime sHOmoke: `artifacts/m5/post-audit-revalidation-0001/`.
- Final regression: `artifacts/m5/post-audit-regression-0001/`; earlier failures/passes retained at their original M5 locations.
- Android prerequisites and later acceptance: [ANDROID_DEFERRED_RUNBOOK.md](ANDROID_DEFERRED_RUNBOOK.md).

Dataset SHA256: `d02c6945c3aec1a825f62130e74c1cd158af4829e9fe9bb4387672ffca49c57f`. Report generated from immutable records; no raw hidden reasoning or model weights are included.
