# S24 Ultra full-app and hardware results — 17 November 2026

The six-thread S24 demo build completed the real question-to-answer flow, repeated its accepted answer, opened Article 508 and returned to the chat, then abstained on an unrelated equipment repair question. The existing validator remained enabled. The installed app uses six CPU generation threads and zero GPU layers. GPU acceleration remains unresolved.

## Matched supported-question timings

| Device | CPU threads | Request | Pipeline seconds | Prefill seconds | Decode seconds | Emitted decode tokens/s |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| S22 Ultra | 4 | historical user demo | 299.70 | 123.64 | 164.39 | 3.66 |
| S24 Ultra | 4 | first session request | 180.28 | 102.65 | 68.54 | 8.78 |
| S24 Ultra | 6 | cold | 130.34 | 57.00 | 65.04 | 9.26 |
| S24 Ultra | 6 | warm | 136.24 | 67.46 | 68.59 | 8.78 |

Pipeline time is the recorded query/session wall time, including lazy initialization when needed. It excludes APK installation, pack import, test startup, queue waiting and UI display. The six-thread visible submit-to-completion observations were 131.216 and 137.081 seconds. The two S24 six-thread pipeline times were 130.341 and 136.237 seconds.

The S24 six-thread first result took about 43.5% of the historical S22 time, an observed 2.30-fold speed ratio. The S24 four-thread result took 180.276 seconds. These are sequential development observations with different thermal and cache states, rather than a randomized controlled hardware benchmark. The first request in a new app model session is labeled `cold` in raw results; it is not a cold OS file-cache measurement. Repetition did not become faster.

All four recorded supported responses have identical final text, 923 prompt tokens, 694 evidence tokens, 602 emitted tokens, 503 reasoning tokens and 99 final-plus-terminal tokens. Decode throughput includes hidden reasoning and terminal tokens. It is not the rate of user-visible answer words. The reasoning count records emission through the reasoning closing marker; private model reasoning is not included in this report.

## Question, actual answer and manual source review

Question

> Mon ancien service ouvre de nouveau le même poste dix mois après la réduction d'effectif qui m'a touché. J'étais permanent. Ai-je une priorité et y a-t-il une condition si on me rappelle ?

Actual final answer, identical in the S22 record, S24 four-thread run and both six-thread runs

> Oui, vous avez priorité en tant qu'ancien salarié permanent. Selon l'article 508, l'employeur recrute par priorité dans une spécialité donnée les anciens salariés permanents ou, à défaut, les salariés temporaires licenciés depuis moins d'un an pour la réduction du nombre d'emplois ou la cessation temporaire d'activité. Dans tous les cas, les salariés doivent rejoindre leur poste de travail à la date fixée par l'employeur [S1].

Retained source S1, Article 508

> L'employeur recrute, par priorité, dans une spécialité donnée, les anciens salariés permanents ou, à défaut, les salariés temporaires, licenciés depuis moins d'un an par suite de la réduction du nombre d'emplois dans la spécialité ou de cessation temporaire de l'activité de tout ou partie de l'entreprise ou les salariés qui ont dû être remplacés à la suite de maladie. Dans tous les cas, les salariés doivent rejoindre leur poste de travail à la date fixée par l'employeur.

The answer supports priority for the former permanent employee in the situation described and gives the required return date condition. It retains the same-specialty, former-permanent/temporary ordering and less-than-one-year qualifications in its explanation. The stated ten-month interval falls within that recorded source condition. It introduces no additional deadline, compensation amount or invented procedure. This is a source-based development review of the supplied article, not an independent legal assessment or a general accuracy score.

All six retrieved passages are retained in `run-0006/results.json`. Their articles are 508, 510, 351, 458, 231 and 136. Article 508 was retrieved by the actual app. No manually supplied passage bypassed retrieval. Some other retrieved articles are irrelevant to this narrow question. Successful generation here does not establish multi-article retrieval quality.

The instrumentation clicked the answer's citation, waited for UI idle, captured `cold-source.png` and returned to the chat. The screenshot was then manually checked to confirm that navigation reached the source page. Visual inspection confirms the Article 508 title and source identity on that screen. Its long provenance block places the canonical passage below the screenshot's fold. This check proves navigation and the displayed identity, not a complete usability review of the source page.

## Unsupported control

Question

> J'ai une cafetière au travail dont le réservoir fuit. Quelle taille de joint faut-il commander pour la réparer ?

The app returned `INSUFFICIENT_EVIDENCE` and displayed its missing-evidence message. No final repair recommendation or citation was exposed. It took 94.752 seconds, with 735 prompt tokens, 526 evidence tokens and 360 emitted tokens, of which 351 were reasoning. The development-ranked path still sent unrelated Labour Code passages to the model; the model abstained. This is one passing unsupported control, not calibrated admission evidence. See `unsupported-answer.png` and the complete retrieved passages in the JSON.

## CPU and GPU investigation

The app-JNI performance probe used the same 923-token prompt, a 2,048-token context and an intentional 128-token output cap. Four threads took 79.480 seconds prefill plus 18.522 seconds decode. Six threads took 71.179 plus 17.072 seconds. These deliberately incomplete generations were not scored as answers. Eight threads remained unfinished more than five minutes after the six-thread row was written, with sampled process CPU near 680%. That identified test process was stopped and its completed rows were retained. No completed eight-thread latency is claimed.

A separate existing llama.cpp 8642541b2 / build 11960 runtime detected Adreno 750 with Vulkan. The app's pinned JNI is commit 19e28a27702117d8f2eb16b825b9a308111f67d9. The standalone 12-layer GPU configuration completed two synthetic 128-prompt-plus-64-generation samples, 17.428 and 24.344 seconds. Its reported combined-workload throughput was 9.45 tokens/s; this cannot be compared with decode-only throughput in the app table. Full offload terminated with segmentation fault, exit 139. The standalone initial CPU matrix also stalled and was preserved as incomplete. These probes neither establish the best GPU configuration nor prove GPU acceleration impossible on this phone.

Six threads were selected for the S24 demo because they completed the matched native probe and the complete real-app confirmation. Debug BuildConfig exposes `GENERATOR_THREADS=6`, ProductSession passes it to the generator and diagnostics reports it. Release and demo build variants retain their previous four-thread defaults; the delivered APK is the tested debug build. Eight-core utilization and functioning CPU/GPU combined inference have not been delivered.

## Build, identity and resource checks

- Android JVM suite passed 110 tests, zero failures and errors. Final device instrumentation passed one composite test containing three actual queries and source navigation, `OK (1 test)`, 371.749 seconds. This is not three independent instrumentation tests.
- Actual Granite ONNX encoding, SQLite sparse search, dense search, fusion, six-chunk packing, native LFM2.5 generation, reasoning removal and existing validation ran on device.
- Context remains 6,144 tokens, maximum rendered prompt 2,400, six evidence chunks, existing final reservation and unchanged French generation profile. The supported prompt used only 923 tokens, so this run does not stress the maximum context.
- Profile SHA-256 remains `716768fa07c105b905b060229f4266039733333b7fa3194151456a09b691ca5e`. ARM64 JNI remains `fc9128fad9c117ff78bff633a4203c6469671b7f2eced9f06e9c6618d4c98f88`; x86-64 remains `63365f71597371a0920490e9fb090f21a7f88292a0218cc1100ae7e483c735bc`.
- The LFM2.5 GGUF and Granite files were installed in app-private storage with hashes checked. The verified active pack is `org.packrag.dev.labour.l3@0.1.0`, manifest `93cfe387cd6a98a09d451153d277c67696f7ca458f304785d18fa3865aa02568`.
- Across 29 approximate 12-second samples, maximum observed process PSS was 2,473,060 KiB, about 2.36 GiB. This is a sampled process measure, not a guaranteed instantaneous memory peak. Thermal service status ranged from 1 to 2; maximum reported skin temperature across cached/current records was 44.9 C. No precise thermal contribution to latency is inferred.
- Radios remained as the user configured them. The product APK has no INTERNET permission. No Airplane-mode isolation test is claimed.

## Delivery and preserved attempts

The installed S24 APK is `run-0006/PackRAG-S24-CPU6.apk`, 123,216,340 bytes, SHA-256 `9776e77faa908a4cee8bc30a3735ab64d122d2bc5960ba26607de5fa95c20692`. ADB confirmed the installed base APK matches. The app was reopened after testing. Its private assets and installed pack remain in place. The isolated temporary shell benchmark runtime directory and model copy were removed; the local evidence remains.

Original demo APK, prior forks and prior experiment records are preserved. Run 0001 failed in Android-17-incompatible Espresso input handling before inference. Run 0002 completed the accepted four-thread answer but failed source navigation in the helper. Run 0003 failed duplicate immutable-pack installation before inference; runs 0004 and 0005 encountered locked/unavailable UI controls. Helper repairs added idempotent pack identity checking, visible-control waiting, touch input and test-Activity-only keep-screen-on. The final successful run is 0006. Large-file transfer interruptions and resumed hash verification are described in `METHOD.md`. No failed attempt is counted as a passed gate.

The final evidence set contains full exposed answers, retrieved passages, timings, screenshot captures, raw logs, build identities and the hardware probe failures. This task validates this demo flow and an observed performance improvement. It does not establish broad legal-answer reliability, independent approval, general retrieval adequacy or a fully accelerated GPU product.
