# ADR-031 Android synchronization with the ranked six-chunk host path

Date 5 November 2026. The owner requested completing the Android build and a ZIP
of the updated build after identifying that Android retained the old focused
four-chunk path. The owner explicitly set total context to 6,144 tokens.

Use a new versioned generation profile for the app. It retains the pinned LFM2.5
model and official chat template and carries the tested host instructions for a
direct, qualified answer in the user's language with citations. Select the longest
ranked prefix of complete retrieved article or declared section groups that fits
six physical chunks and 2,400 rendered prompt tokens. The previous generic
four-chunk selector and experimental coverage heuristics are historical profiles.
Existing historical profiles keep their exact constants and fixtures.

JNI must allocate 6,144 tokens for this profile, reserve a 16-token boundary and
compute the emitted-token allowance from the actual prompt. Use the pinned
upstream reasoning-budget sampler to reserve 1,024 tokens for final output.
Record actual emitted reasoning/final counts and reject incomplete generations.
Numeric budgets are limits rather than an answer-quality guarantee.

The development app may explicitly use ranked context from uncalibrated packs,
with a visible development warning and diagnostic identity. The release policy
keeps its calibrated admission requirement. Exact-byte verification, applicability
filters, conflicts, source attribution, cancellation and snapshot ownership apply
throughout. This implements the existing host development permission on Android.

Support the existing legacy-compatible schema 1.1 pack and preferred source
language so French canonical evidence reaches generation without an invented
translation. Preserve schema 1.0 English behavior. The experimental rich 1.3 and
Arabic-specific 1.2 formats require their respective readers and are outside this
compatibility port.

Acceptance requires generation/request budgets, grouped-prefix selection,
multilingual source rendering, schema and admission contracts, historical
regressions, native build and hash verification, retrieval/prompt parity and a
runtime smoke on an available emulator or device. Failures are repaired before
packaging. The ZIP includes APKs, complete Android source, pinned native source,
shared build inputs, reproduction instructions, hashes and test records. Existing
instructions keep model weights and installed toolchains outside the ZIP.
