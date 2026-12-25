# Build and run the PackRAG Android demo

The 17 November 2026 checkpoint captures the Android source used for the Galaxy S24 Ultra demonstration. The debug app package is `org.packrag.product.improved`. It uses LFM2.5-2.6B QAD Q4_0 and Granite Embedding 97M Multilingual R2. It retrieves up to six passages, caps the rendered prompt at 2,400 tokens, and runs with a 6,144-token context, six CPU threads, and zero GPU layers.

The Android implementation lives in [product/android](../product/android). The repository includes the Gradle wrapper, Kotlin and C++ source, the two JNI libraries used by the demo, and the French Labour Code development fixture. The [runtime asset manifest](../product/config/asset-downloads.json) pins the model and encoder download locations and SHA-256 hashes. The [toolchain lock](../product/config/toolchain.lock.json) records the build dependencies.

## Build the debug app on Windows

Install Git and Python 3.12. The recursive clone checks out the pinned llama.cpp source.

```powershell
git clone --recurse-submodules https://github.com/wassimbnfr04/PackRAG-MoR.git
Set-Location PackRAG-MoR
git switch --detach bc1fba19467c63801356796e027bb7a7b963fd48
py -3.12 scripts/bootstrap_packrag.py native
py -3.12 scripts/bootstrap_packrag.py tools --download
```

Follow the SDK license prompt. If the tools are already installed, use the tool configuration command in the [build setup guide](GETTING_STARTED_M4.md#b-build-from-source).

```powershell
& .\vendor\android-sdk\cmdline-tools\latest\bin\sdkmanager.bat --sdk_root=vendor/android-sdk --licenses
py -3.12 scripts/bootstrap_packrag.py assets --build-only --download
$buildRun = 'artifacts/local-runs/s24-demo-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
& .\scripts\build_android_portable.ps1 -RunDirectory $buildRun -Variant debug
```

The launcher builds the app and its instrumentation APK, runs the Android unit tests, and writes the APKs and build record in `$buildRun`. Use the debug variant to reproduce the six-thread configuration and load the development fixture. A rebuilt APK is signed by the build machine's debug key. Updating an installed copy in place requires the same signing certificate.

## Install and load the demo assets

Set `$Adb` to the platform-tools executable from the configured Android SDK. Connect an authorized phone and put its serial in `$Device`.

```powershell
$Adb = (Resolve-Path .\vendor\android-sdk\platform-tools\adb.exe).Path
& $Adb devices
$Device = 'YOUR_AUTHORIZED_SERIAL'
& $Adb -s $Device install -r (Join-Path $buildRun 'app-debug.apk')
py -3.12 scripts/bootstrap_packrag.py assets --download
$assetRun = 'artifacts/local-runs/s24-assets-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
py -3.12 -m scripts.v13_install_phone_assets --adb $Adb --serial $Device --package org.packrag.product.improved --include-generator --run $assetRun
& $Adb -s $Device push product/android/app/src/androidTest/assets/s24-labour.kpack /sdcard/Download/packrag-labour-demo.kpack
```

Open PackRAG and [import the development pack](DEVELOPER_IMPORT.md). Activate the French Labour Code pack and use the [demonstration question](../DEMO.md). The expected cited source is Article 508. Tap the citation to open the passage. Once local assets are installed, the app runs without a host server.

## Verified device record

The recorded build passed 110 Android unit tests. The S24 Ultra completed the supported question twice, opened the cited article, and abstained on an unrelated repair question. The original device APK had SHA-256 `9776e77faa908a4cee8bc30a3735ab64d122d2bc5960ba26607de5fa95c20692`. The [device report](../artifacts/s24-2026-11-17-0001/RESULTS.md) includes the actual answer, source and timings. The [GPU experiment](../artifacts/s24-gpu-2026-11-17-0001/RESULTS.md) records why the delivered app uses the CPU backend.
