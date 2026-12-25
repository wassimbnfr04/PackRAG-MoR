# Updated Android build — 5 November 2026

This is the current development build of the complete existing Android application,
with the ranked six-chunk host path ported to Android. It is not a final production
release or a claim that physical-device acceptance has passed. The repository base
is public checkpoint `c593df4e5e8939be2e99f18e190dbe368dd9b480`; this Android port
is an additional local source snapshot. No new GitHub release was created.

## Exact runtime settings

| Item | Updated Android application |
|---|---|
| Application | `org.packrag.product.improved`, version code 2 |
| Version | `1.3.1-ranked6-improved-dev` |
| Generator | Existing pinned LFM2.5-2.6B QAD Q4_0 |
| Encoder | Existing pinned Granite multilingual 97m r2, 384-dimensional CLS/L2 |
| Native source | llama.cpp `19e28a27702117d8f2eb16b825b9a308111f67d9` |
| Backend | Existing CPU backend, four threads by default; this port does not add GPU offload |
| Profile | `ranked-six-6144-v1` |
| Actual context | **6,144 tokens** |
| Rendered prompt cap | 2,400 tokens, including instructions, question, evidence and chat-template tokens |
| Evidence cap | Six physical chunks, as complete retrieved article/declared-section groups |
| Selection | Longest fitting ranked group prefix; no experimental coverage selector |
| Emitted-token maximum | `6144 - actual_prompt_tokens - 16` |
| Reasoning budget | `emitted_maximum - 1024`, using the pinned upstream native budget sampler |
| Final reserve | 1,024 tokens within the emitted allowance |
| Sampling | Greedy, as in the compared host baseline |
| Answer language | User's question language; French pack text does not force a French UI |

For a 2,400-token prompt the emitted allowance is 3,728 tokens and the reasoning
budget is 2,704. A forced reasoning closing token and UTF-8 completion are handled
by the upstream sampler. These budgets are ceilings and reservations, not measured
answer lengths or a guarantee of correctness. Actual partition counts are recorded
by the runtime after generation.

## Changes and their reasons

1. Added a hash-pinned generation profile in `product/config` and app assets. The
   app selects it explicitly. Historical 2,048-token and 3,072-token/QUOTES profiles
   remain available for reproducibility and their original regression tests.
2. Replaced the application's focused four-chunk preparation path with ranked
   complete-group prefixes. Search remains exact aliases plus BM25 and dense search,
   RRF 60, 24 candidates per branch, 16 local fused candidates and 32 across packs.
   Groups contain retrieved members; this does not automatically fetch an entire
   article or undeclared dependencies. A group is never split to squeeze it in.
3. Measured complete rendered prefixes with the actual tokenizer interface. The
   largest prefix that fits 2,400 tokens wins. A later group is not substituted for
   a higher-ranked group merely because it is shorter. Required conflict companions
   and unresolved conflicts still fail closed.
4. Propagated the profile through session, prompt/request ownership and diagnostics.
   Prompt size determines the generation allowance. JNI accepts the new context
   and applies the same bounds independently, rather than relying on Kotlin alone.
5. Linked the pinned upstream reasoning-budget sampler into the Android native
   library. It closes the reasoning phase before the final reserve is consumed.
   Raw reasoning remains transient and is cleared; reported diagnostics are counts.
6. Supported the existing schema 1.1 French compatibility pack. Its declared preferred
   canonical language can reach the generator with its original hash and source
   identity. Schema 1.0 keeps its existing English compatibility requirements. The
   richer experimental 1.2/1.3 pack formats have not been silently declared supported.
7. Made the development context permission explicit: when an active pack is
   uncalibrated, this development profile may use its ranked context. The original
   relevance flags are preserved in diagnostics, the admission profile is identified,
   and the UI displays an uncalibrated-context warning. This is a development test
   permission, not calibrated admission. Strict release policy still rejects
   uncalibrated and unsigned development packs.
8. Updated both native binary identity pins after compiling ARM64 and x86-64. The
   ZIP contains the actual APKs and their hashes, rather than only source claiming
   to correspond to an unspecified old binary.
9. Added complete native source to the source ZIP, with a file-by-file manifest.
   Bootstrap/build identity checks now support a ZIP without `.git`, while still
   requiring the correct clean commit when a Git checkout is present. Modified,
   missing and additional archive source files fail verification.
10. Added the explicit `--package org.packrag.product.improved` asset-install option.
    The historical default package remains unchanged for old instructions.

No path/integrity checks, SQLite validation, source hashes, snapshot ownership,
declared conflict protection, cancellation, citation checks or truncation rejection
were removed. The developer unsigned-import feature already existed. Its integrity
checks do not authenticate an unsigned publisher. Neither citations nor signatures
establish that an explanation is factually supported.

## Validation and limits

- Build 0001 compiled both native ABIs and the application. It was an intermediate
  build used to obtain the actual library hashes; it is not the delivered APK.
- Subsequent build records capture the pin update, instrumentation fixture and ZIP
  build helpers. The delivered build is identified in `BUILD_STATUS.json`.
- The complete existing host regression suite passed: **1,646 passed**, zero failures,
  errors or skips. Separate targeted distribution tests cover the added archive
  verification, including mutation and unsafe-path rejection.
- Android JVM unit tests cover historical contracts, six-chunk grouped-prefix
  selection, dynamic budgeting, profile identity, preferred French canonical text,
  altered-span rejection and schema 1.1/strict legacy compatibility. Exact final
  counts and XML are in the ZIP results directory.
- Froze **142 host retrieval cases** with actual host Granite query vectors, expected
  shortlists, relevance flags, selected IDs, prompt hashes and token counts. They
  span Labour Code, repair, software and synthetic similar-device repair cases.
  Fixture preparation reproduced the saved host shortlists and made **zero generation
  calls**. This is fixture preparation, not a passed Android parity run.
- Added Android instrumentation for all 142 cases using actual Android SQLite/FTS
  and native GGUF tokenization, plus a separate small native generation smoke with
  a one-token reasoning budget to exercise forced closing. These tests are prepared
  and compile; they have **not run successfully** during this update.
- No phone was connected; the owner stated the phone was unavailable. The installed
  emulator lacked acceleration. Software launch attempts remained ADB-offline with
  suspended VM threads. No instrumentation test began, and no phone performance,
  Android answer quality, UI acceptance or completed generation is claimed.

The next device gate is therefore real retrieval/prompt parity, then native generation
and an interactive cited answer/source-view check. Existing host answer reviews and
benchmarks remain historical evidence; this build does not turn their scores into
new Android results. No-pack conversation, model message-history conditioning,
automatic language-adaptive retrieval and the researched coverage changes remain
separate work. This port does not promote those proposals.

## What the ZIP includes

`build/` contains the development application APK and its instrumentation APK.
`source/product/android/` is the full current Android Gradle project, including
Kotlin, Java, C++, manifests, resources, tests and the Gradle wrapper. The source
tree also includes shared configuration/schema, builder/reference implementation,
scripts, documentation and recorded history. `source/vendor/llama.cpp/` contains
the pinned native source, licenses and upstream vocabulary/test fixtures. Upstream
vocabulary-only GGUF fixtures contain no generator model tensors.

Runtime LFM GGUF weights and Granite ONNX weights, private owner signing material,
installed SDK/NDK/JDK/Gradle distributions, caches, Git metadata and intermediate
compiled objects are excluded. Model download URLs, hashes and restoration scripts
are included. Non-weight tokenizer/configuration files needed by build tests are
included. The APK needs the separate runtime assets to generate answers.

Read `MANIFEST.json` for every packaged path, size and SHA-256. `SHA256SUMS.txt`
provides the same file checksums. Historical source capsules in `source/artifacts`
are audit records; the current application source is always `source/product/android`.

## Install the existing APK with ADB

Use Python 3.12 for the stdlib setup/install helpers. Set your current directory to
the extracted ZIP's `source` folder. Supply the path of an installed ADB executable.

```powershell
$Adb = 'C:\path\to\android-sdk\platform-tools\adb.exe'
$Device = 'YOUR_AUTHORIZED_SERIAL'
& $Adb devices -l
& $Adb -s $Device install -r ..\build\PackRAG-Android-ranked-six-6144-development.apk
```

Restore assets from an existing local asset root with the manifest's relative
layout, or explicitly choose the download command. Do not run both unnecessarily.

```powershell
py -3.12 scripts/bootstrap_packrag.py assets --from-root 'C:\path\to\existing-assets'
# Alternative, only when a download is wanted:
# py -3.12 scripts/bootstrap_packrag.py assets --download
$RunTag = Get-Date -Format 'yyyyMMdd-HHmmss'
py -3.12 -m scripts.v13_install_phone_assets --adb $Adb --serial $Device `
  --package org.packrag.product.improved --include-generator `
  --run "artifacts/local-runs/$RunTag-assets"
& $Adb -s $Device push export/labour-code-L3-android-dev-0001.kpack /sdcard/Download/PackRAG-French-development.kpack
& $Adb -s $Device shell am start -n org.packrag.product.improved/org.packrag.product.MainActivity
```

Use the app's import action and choose the French development pack in Downloads.
The model/encoder files go to the app's private `files/models` directory, rather
than into the APK. The installation helper hashes files before and after transfer.
It refuses silently replacing an existing mismatched asset. The French pack is
development/test content, not an independently approved legal product.

## Rebuild from the complete source ZIP

The ZIP contains llama.cpp itself, so no submodule download is needed. The wrapper
requires exact Gradle 9.6.0; its distribution checksum is pinned. Use an installed
Android SDK/NDK/JDK matching `product/config/windows-toolchain-downloads.json` and
the Gradle files. External toolchains are restored separately, never implied to be
inside this ZIP.

```powershell
py -3.12 scripts/bootstrap_packrag.py native
py -3.12 scripts/bootstrap_packrag.py configure `
  --sdk 'C:\path\to\android-sdk' --java-home 'C:\path\to\jdk-17'
py -3.12 scripts/bootstrap_packrag.py assets --build-only --verify-only
.\scripts\build_android_portable.ps1 -RunDirectory artifacts/local-runs/my-fresh-build -EmulatorNative
```

Add `-Offline` only if the Gradle distribution and all build dependencies are already
cached. `-EmulatorNative` includes both ARM64 and x86-64. Without it the development
build targets ARM64. This is a development-signed APK, not a production signing key.

## Run the prepared device or emulator tests

Use an already booted x86-64 emulator for the dual-ABI APK or a connected ARM64 phone.
The runtime model and template must first be installed under the improved app UID.

```powershell
& $Adb -s $Device install -r ..\build\PackRAG-Android-ranked-six-6144-tests.apk
& $Adb -s $Device shell am instrument -w -e class `
  'org.packrag.product.RankedSixDeviceTest#retrievalAndPromptParityFor142FrozenHostCases' `
  org.packrag.product.improved.test/androidx.test.runner.AndroidJUnitRunner
& $Adb -s $Device exec-out run-as org.packrag.product.improved cat files/ranked-six-parity-result.json
& $Adb -s $Device shell am instrument -w -e class `
  'org.packrag.product.RankedSixDeviceTest#boundedNative6144Generation' `
  org.packrag.product.improved.test/androidx.test.runner.AndroidJUnitRunner
& $Adb -s $Device exec-out run-as org.packrag.product.improved cat files/ranked-six-native-smoke.json
```

Do not label a hung, interrupted or missing-result run as passed. The tiny smoke is
a sampler/contract check, not the 142-case answer-quality benchmark. Review actual
answers with their evidence separately before any accuracy claim.
