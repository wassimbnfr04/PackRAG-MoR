# Build and run PackRAG on Android

The November 22 source update includes the redesigned chat, pack picker, asset setup, filters and source reader. The app shows the cited passage when you open a citation. The original pack identity and source location are available under **Source details**.

The debug package is `org.packrag.product.ui`. It keeps its own asset files and active packs, so you can install it alongside the November 17 demo. The generation stack uses LFM2.5-2.6B QAD Q4_0, Granite Embedding 97M Multilingual R2, up to six passages, a 2,400-token prompt limit and a 6,144-token context. The debug build uses six CPU threads and the pinned JNI libraries.

## Build

Clone the repository with its pinned native dependency. Install Git and Python 3.12 and follow the [Windows Android tool setup](GETTING_STARTED_M4.md#b-build-from-source). You can use the recorded tool installer or configure your existing JDK 17 and Android SDK.

```powershell
git clone --recurse-submodules https://github.com/wassimbnfr04/PackRAG-MoR.git
Set-Location PackRAG-MoR
py -3.12 scripts/bootstrap_packrag.py native
py -3.12 scripts/bootstrap_packrag.py assets --build-only --download
$buildRun = 'artifacts/local-runs/android-ui-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
& .\scripts\build_android_portable.ps1 -RunDirectory $buildRun -Variant debug
```

The output folder contains the debug app, instrumentation APK and test record. Add `-EmulatorNative` to the build command for an APK with the x86-64 library as well as ARM64.

## Install, set up and ask a question

Use the `adb` executable from your configured Android SDK. Connect an authorized phone, then substitute its serial for `YOUR_AUTHORIZED_SERIAL`.

```powershell
$Adb = (Resolve-Path .\vendor\android-sdk\platform-tools\adb.exe).Path
& $Adb devices
$Device = 'YOUR_AUTHORIZED_SERIAL'
& $Adb -s $Device install -r (Join-Path $buildRun 'app-debug.apk')
py -3.12 scripts/bootstrap_packrag.py assets --download
$assetRun = 'artifacts/local-runs/android-ui-assets-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
py -3.12 -m scripts.v13_install_phone_assets --adb $Adb --serial $Device --package org.packrag.product.ui --include-generator --run $assetRun
& $Adb -s $Device push product/android/app/src/androidTest/assets/s24-labour.kpack /sdcard/Download/packrag-labour-demo.kpack
```

On your phone, open **PackRAG**, choose **Import a pack**, then activate the French Labour Code development pack. Use the [demo question](../DEMO.md) and tap the answer's citation to read the passage. You can also import the model files through **Set up offline files**. Asset versions and SHA-256 hashes are pinned in [the asset manifest](../product/config/asset-downloads.json). An in-place update needs the same app signing certificate as the installed copy.

## Validation record

The redesign's recorded build passed 110 Android host tests. Its instrumentation includes pack import, large-font query controls, source navigation and a device test that uses installed model assets. The measured question-to-answer results in the [S24 report](../artifacts/s24-2026-11-17-0001/RESULTS.md) belong to the November 17 demo build. Clone its exact commit using the [original demo guide](ANDROID_DEMO_CHECKPOINT.md) to reproduce that configuration.
