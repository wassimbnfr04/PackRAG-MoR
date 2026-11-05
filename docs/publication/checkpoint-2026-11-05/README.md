# Current implementation publication, 5 November 2026

The owner requested updating the existing public `wassimbnfr04/PackRAG-MoR`
repository to the latest local implementation. The previous remote main was
`6d754183f410c6a9880d6d14336656b3d171313d`, the October M4 distribution repair.
This checkpoint includes the cumulative implementation, current development app,
pack builders, experiment scripts, text evidence and research through 5 November.

The working source is `PackRAG-Improved-2026-10-27`. Publication was prepared on
`codex/checkpoint-2026-11-05`, with the current source exported for regression.
The existing M4 and later local experiment outputs retain their original bytes.
Historical source manifests apply to their recorded checkpoints.

Current Android source includes all 182 Kotlin files and three Java helpers under
`product/android`, together with native integration and build files. The wrapper
JAR and the pinned llama.cpp gitlink are included. Python runtime, builders,
scripts, current tests, corpus provenance and the durable STATUS/PLAN/DECISIONS
records are part of this update. `CURRENT_SOURCE_MANIFEST.json` records current
implementation file identities and relevant fixtures.

The publication selection retains existing tracked history and adds current
source plus lightweight experimental evidence. It excludes newly generated
browser profiles, temporary test trees, caches, model weights, executable
toolchains, APKs, actual private signing material, repeated source capsules and
large rebuilt pack databases. Small test packs and public verification keys are
included where selected. The documented public signature-vector seed remains a
test fixture. Large local artifacts remain available in the working directory.
Asset downloads and checksums are in `product/config/asset-downloads.json` and
the toolchain locks. Model weights require separate restoration.

The first workspace regression used Windows' legacy text decoding and the
restricted sandbox. It produced 1,643 passing tests, two Unicode fixture-decoding
failures and one hard-link permission failure in the installer test. The complete
source export was then tested with Python UTF-8 mode and the required filesystem
access. All 1,646 tests passed, with zero failures, errors or skips. Original logs
and JUnit XML for both runs are retained in this directory. On Windows, use
`python -X utf8 -m pytest product/tests tests` from the repository root.

This publication did not run new generation, Android compilation or physical
device acceptance. Existing device evidence remains historical and bound to its
recorded source/APK. The current six-chunk host evaluation and experimental
policies have their own records and limitations. See
`docs/CURRENT_CHECKPOINT_2026-11-05.md` for the feature and experiment map.
