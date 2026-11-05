# ADR-016: Explicit unsigned developer import

Date: 2026-10-27. Status: implemented; bounded host/Android acceptance passed (see STATUS.md).

The owner retained pack import and requested easier developer iteration, an
independent project copy, and an honest account of removed security restrictions.
This work is confined to `PackRAG-Improved-2026-10-27`, branch
`codex/developer-import-improvements`. The original checkout and experimental
outputs remain unchanged. A predefined download catalog is not being implemented.

## Decision

Permit packs with no `manifest.sig` only through an explicit development import
policy. The development Android app enables that policy; host callers must opt in.
Signed packs still undergo signature verification. An invalid or unknown signature
does not silently fall back to unsigned acceptance. Release/demo builds retain
signed-only import. The developer workflow does not require obtaining, distributing
or registering a publisher signing key.

Unsigned means publisher identity is **not authenticated**. Manifest payload hashes
detect inconsistent/corrupted contents; someone can replace both contents and their
hashes. Neither signing nor hashes establish factual correctness. The app and host
audit must disclose this distinction. Existing schema publisher/key fields remain
compatibility metadata and confer no trust on an unsigned pack.

Keep bounded archive parsing, path checks, canonical/bounded manifest parsing,
payload hashes, database/index validation, embedding compatibility, read-only
query snapshots, atomic activation and rollback. These prevent broken imports and
incorrect runtime inputs; they are not obstacles to useful generation. Keep current
retrieval and model-quality gates until separately demonstrated defects are repaired.

## Acceptance

- Unsigned development import validates and reaches the real retrieval/selection/
  output pipeline in a synthetic integration test; release mode rejects it.
- Corrupted payloads, unsafe archives, incompatible profiles and bad signatures
  still fail. No private signing key is needed by the unsigned workflow.
- Android host tests cover unsigned parsing and archive policy; an APK must build.
- Device import/reopen checks, if not executable, are explicitly pending rather
  than described as passed. Native model quality is unchanged by this work.
- Every removed/bypassed restriction and its consequence is recorded.

Verification completed: the synthetic integration, broad host regressions, 101
Kotlin/JVM tests, offline APK build and one isolated Samsung registry/import check
passed. A final one-call actual Granite/LFM host smoke also produced an accepted,
source-supported answer from an unsigned pack (11.532 seconds after model setup).
This adds actual runtime integration evidence, not a model-quality promotion.

This ADR does not promote the experimental MSA answerer, fix conversation memory,
claim source entailment, or authorize publication.
