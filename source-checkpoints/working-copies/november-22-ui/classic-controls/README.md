# PackRAG for Android

This copy uses the earlier PackRAG chat layout and its monochrome theme. The controls use a compose icon for new chat, a plus for pack import, a labeled Filters control, and a round send or stop button. The interface follows the conversation and navigation patterns in the [ChatGPT Android app](https://play.google.com/store/apps/details?id=com.openai.chatgpt&hl=en) and its [classic mobile guide](https://help.openai.com/en/articles/8142208-using-the-chatgpt-mobile-app-classic-experience).

## Use the app

1. Install **PackRAG.apk** and open **PackRAG**. It installs beside **PackRAG Improved** and keeps its own files and packs.
2. Tap **+** beside **Filters** to import a knowledge pack. Choose your `.kpack` file from **Downloads → PackRAG**. The demonstration pack is also supplied in the `export` folder.
3. Open the menu and choose **Local model & files**. Pick the four files listed below or tap **Check files** if they have already been installed.
4. Ask a question. Tap the citation next to an answer or its source row to see the passage. The top bar has **Back** and **Copy passage**, and optional **Source details** are below the passage.

| Setup file | Name in Downloads |
| --- | --- |
| Answer model | `LFM2.5-2.6B-QAD-Q4_0.gguf` |
| Chat template | `chat_template.jinja` |
| Search tokenizer | `tokenizer.json` |
| Search model | `model.onnx` |

Tap the PackRAG title in chat to see which packs are active. Open a pack to turn it on or off or remove it. To see a technical check, use **Show diagnostics** in the menu or open the details below the relevant file or passage.

## Build the copy

The Android source is in `product/android`. Use JDK 17, Android SDK 37 with Build Tools 37.0.0, and the included Gradle 9.6.0 wrapper. The supplied `local.properties` points to the SDK already installed on this computer. The rendering code uses the pinned JNI libraries and generation profile from the working demo.

```powershell
Set-Location .\product\android
.\gradlew.bat -PpackragEmulatorNative=true :app:assembleDebug :app:assembleDebugAndroidTest testDebugUnitTest
```

The APK is `app/build/outputs/apk/debug/app-debug.apk` and its package is `org.packrag.product.ui`. The four runtime files are installed separately. The small tokenizer fixture in this copy is used by the tokenizer parity test. The demonstration APK accepts the previously supplied test pack.

See [UI_CHECKS.md](UI_CHECKS.md) for device screenshots, checks and the scope of the citation replay.
