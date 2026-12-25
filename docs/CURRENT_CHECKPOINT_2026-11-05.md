# PackRAG source checkpoint, 5 November 2026

Subsequent local Android work is documented in
[Updated Android build](ANDROID_UPDATED_6144.md): ranked six-chunk preparation,
2,400-token prompt and 6,144-token native context. Its APK/source ZIP has separate
validation records; device acceptance remains pending. This section below describes
the earlier published source checkpoint, not a device acceptance result for the new APK.

This GitHub update captures the current improvement workspace. It includes the
cumulative implementation and documented experiments that followed the October
M4 distribution. The default branch is the current source checkpoint. The M4
release download remains a historical build with its original acceptance record.

| Location | Current content |
|---|---|
| `product/android` | Complete Kotlin/Java app, core model, retrieval, embedding, registry, source viewer and native-generator integration, including developer import and admission changes |
| `product/packrag` | Python reference runtime, source identity, retrieval, admission, evidence selection, generation policies and validation |
| `kpack_builder` | Shared format tools and French Labour Code ingestion, structure, search layers and evaluation tooling |
| `scripts` | Build/bootstrap, asset checks, developer import, host/phone experiments and measurement tools |
| `product/tests`, `tests` | Format, security, runtime, retrieval, builder and publication regression tests and fixtures |
| `corpus/labour-code` | Text provenance, extraction, reviewed development annotations and retrieval evaluation records |
| `artifacts/labour-pack` | Host generation comparisons, source-based review, retrieval traces and versioned reports |
| `artifacts/improvements` | Cross-domain, budget, scope and language research with original case records |
| `STATUS.md`, `PLAN.md`, `DECISIONS.md`, `docs/adr` | Implementation history, open gates and decision records |

The generator reference remains LFM2.5. Other models were comparison candidates.
The latest host benchmark keeps six physical chunks, a maximum 2,400-token
rendered prompt and 6,000 total tokens. See the
[corrected six-chunk report](../artifacts/improvements/six-chunk-baseline-correction-2026-11-05-0001/RESULTS.md).
Its 142 questions include 124 supported or partial cases. Complete evidence reaches
the prompt on 107/124, including 31/41 multi-evidence questions. Those are
development evidence-preparation scores. They do not establish independent
real-world answer accuracy or Android performance.

The default development APK package is `org.packrag.product.improved`.
[Developer import](DEVELOPER_IMPORT.md) documents the unsigned development path.
The shared application, strict import path and historical release still have their
own configurations. Experimental host policies and proposed language routing have
not all passed the gates for Android integration. No-pack conversation and message
history remain open work.

For current research, read the
[multi-evidence study](../artifacts/improvements/evidence-contract-research-2026-11-04-0001/RESEARCH.md),
[cross-language study](../artifacts/improvements/cross-language-retrieval-research-2026-11-05-0001/RESEARCH.md)
and their budget-qualified traces. Some early studies used four chunks. Their
historical files retain those settings. Subsequent comparisons use six.

Restore model and external toolchain assets using the checksum-pinned manifests
and [setup guide](GETTING_STARTED_M4.md). The source includes the Gradle wrapper,
build launcher, download/verification helpers and the pinned llama.cpp submodule.
Run `git submodule update --init --recursive` after cloning. Local model weights,
installed SDK/NDK/JDK/Gradle distributions, browser profiles, temporary test trees,
private signing custody and large rebuilt pack databases stay outside this Git
checkpoint. Small public test fixtures and the explicit signature test seed are
retained. Original large research artifacts remain in the local workspace.

The publication audit and regression results are recorded under
`docs/publication/checkpoint-2026-11-05`.
