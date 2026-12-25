# S24 Ultra GPU follow-up results — 17 November 2026

**GPU execution works on this S24, but the tested accelerated paths failed the real-answer gate. Keep the verified CPU6 app installed.** Full31-layer offload completed both a short benchmark and a real6144-context prompt. The real run exhausted1024 generated tokens without a finalized answer. Another GPU configuration returned unrelated text and a third crashed. The CPU control answered the same retrieved question correctly.

No product source or installed APK was changed by this follow-up. The installed APK SHA256 remains9776e77faa908a4cee8bc30a3735ab64d122d2bc5960ba26607de5fa95c20692. App GPU layers remain0. All temporary shell runtime/model files from this experiment were removed, app-private assets retained and PackRAG reopened. No downloads, new model, radio changes or power-setting changes were involved.

## What was actually tested

Same LFM2.5-2.6B-QAD-Q4_0 checkpoint, hash a247afd6414918eac8e520a9e6137dc271235461ecbe1180462221d5b8d40b03. DeviceSM-S928B, SM8650, Adreno750. Isolated Android llama.cpp8642541b2/build11960 with its locally built Vulkan plugin. This runtime differs from the product's pinned19e28a27702117d8f2eb16b825b9a308111f67d9 JNI. These are **model-only GPU diagnostics** using the exact evidence previously retrieved by the actual app, not a GPU-enabled end-to-end APK.

The corrected real replay has the original system instructions, question and six actually retrieved passages, same order,923 prompt tokens,6144 context,CPU6,greedy and1024 maximum generated tokens. CPU and default GPU1 use256/128 batch/microbatch. GPU12 no-host uses the same256/128; final full31 uses64/32 with no-host. The latter is a configuration feasibility check, not a one-variable comparison with CPU. Retained input bytes were hash-checked on-device.

## Real-prompt results

| Configuration | Prefill seconds | Decode seconds | Reported decode tokens/s | Reported decode runs | Exposed-answer review |
| --- | ---: | ---: | ---: | ---: | --- |
| CPU6 | 95.498 | 57.449 | 10.24 | 588 | Source-supported, complete |
| GPU1, default buffers | 106.035 | 84.323 | 12.13 | 1023 | Unrelated English essay, capped unfinished |
| GPU12, no-host | unavailable | unavailable | unavailable | unavailable | Exit139 before any output |
| GPU31,64/32,no-host | 139.982 | 121.045 | 8.45 | 1023 | Cap exhausted, no finalized answer |

CPU prefill plus decode was 152.947 seconds; default GPU1 was 190.357; full GPU was 261.027. Poll-observed process wall times were164.172,194.672 and266.187 seconds respectively. GPU12 exited after30.657 observed seconds. Polling granularity adds up to roughly10 seconds and process time includes other work. Decode speed includes model reasoning; faster emission of an incorrect answer is not a usable performance improvement. These arms produced different token counts, so their total times do not isolate hardware speed alone.

The earlier installed-app CPU6 result of130.341 seconds used the product JNI and full query pipeline. It is preserved in the previous experiment; it should not be treated as the same runtime/configuration as this CLI CPU control. Here the CPU control is the matched runtime comparator. No phone end-to-end GPU speedup is claimed.

## Question and manual source-based review

The question asks whether a former permanent employee has priority when the same job reopens ten months after a workforce reduction, and what condition applies when recalled. Article508 is S1 in the exact retained prompt. The complete six passages, original question and instructions are in demo-prompt-cli-lf.txt, with provenance in demo-prompt-identity.json and PROMPT_SETUP_CORRECTION.json.

CPU actual final text, excluding the executable's display footer

> Oui, vous avez priorité en tant qu'ancien salarié permanent. Selon l'article 508, l'employeur recrute par priorité dans une spécialité donnée les anciens salariés permanents ou, à défaut, les salariés temporaires licenciés depuis moins d'un an pour la réduction du nombre d'emplois ou la cessation temporaire d'activité. [S1]
>
> La condition est que vous devez rejoindre votre poste de travail à la date fixée par l'employeur. [S1]

Manual review found both requested points supported by retained Article508: priority with the category/specialty/less-than-one-year qualifications and return on the employer's fixed date. This is an unblinded development review against the supplied source, not independent legal approval. The CLI arm did not execute the product validator or UI.

The default GPU1 answer instead begins “Multi-Dimensional and Temporal Analysis of Organizational/Company Context” and continues an English organizational-theory essay. Every paragraph was inspected. It does not answer the question or cite S1 and ends mid-sentence at the ceiling. Its complete exposed output is question-gpu-best-corrected/final-answer.txt. Successful exit0 did not make this response acceptable.

GPU12 no-host produced no output. Its quality is unscorable because execution failed. Full GPU31 completed native execution but emitted no reasoning closing marker and no finalized answer within1024 generated tokens. Its substantive correctness cannot be scored as if a complete answer existed. This does not establish what it would do with a larger output ceiling. Neither GPU arm passed the functional answer gate. Per-arm review JSON files retain these distinctions.

## Short screen and genuine offload

One sample per initial configuration,128 prompt plus64 generation tokens, six CPU threads, flash attention off and no warmup. Times below are the combined synthetic workload, **not decode-only tokens/s**.

| Requested GPU layers | Batch/microbatch | Workload seconds | Record |
| ---: | --- | ---: | --- |
| 0 | 256/128 | 3.635 | cpu6 |
| 12 | 256/128 | 16.064 | gpu12 |
| 20 | 256/128 | 17.117 | gpu20 |
| 30 | 64/32 | 18.793 | gpu30-small |
| 31 | 64/32 | 34.629 | gpu31-small |
| 1 | 256/128 | 13.838 | gpu1 |
| 4 | 256/128 | 22.027 | gpu4 |
| 8 | 256/128 | 23.975 | gpu8 |

Verbose logs confirm offload counts, including31/31, and actual Vulkan weight buffers. Default GPU12 placed479.06MiB of weights in Vulkan0; full31 placed1307.12MiB there. KGSL counters and frequency samples confirm real GPU activity, with the full real-prompt run showing samples close to100% device busy. These counters are device-wide and sampled, not an isolated-process utilization measurement. They do not establish maximum achievable phone performance.

The fastest default screening setting, GPU1, was confirmed at13.217 seconds in a second run. Its nominal one layer includes zero repeating layers and only0.01MiB GPU model weights. It is not evidence of useful bulk weight acceleration. Its real answer failed regardless of timing.

## Host-buffer investigation

Default partial offload put much CPU-executed weight data into Vulkan_Host, while CPU-only used CPU_REPACK. The existing --no-host option allows optimized CPU extra buffers. Logs show GPU12 no-host retaining1032.52MiB CPU_REPACK plus479.06MiB GPU weights. Three added short checks were bounded follow-ups to this observed difference.

| Check | GPU layers | Workload seconds |
| --- | ---: | ---: |
| cpu6-late-nohost | 0 | 14.186 |
| gpu1-nohost | 1 | 5.165 |
| gpu12-nohost | 12 | 15.037 |

The initial CPU sample was3.635 seconds and the late CPU sample14.186. Thermal state rose during sequential testing, so these short runs have substantial variability and do not calibrate a definitive speed ratio. GPU1 no-host improved allocation behavior, but a fast synthetic run cannot establish answer correctness. The substantial GPU12 no-host configuration crashed on the actual question. No host-buffer setting was promoted into the app.

## Crash diagnosis and limits

The GPU12 native trace reports SIGSEGV/SEGV_MAPERR in the Adreno driver vkGetDeviceFaultInfoEXT. Symbolized local frames show queue submission catching a vk::DeviceLostError, followed by the runtime's device-fault-reporting helper and a driver crash while retrieving fault details. GPU_FAULT_DIAGNOSIS.md, own-native-crashes.txt and crash-symbolization.txt preserve the direct evidence. The original failing shader and exact cause of device loss remain unidentified. The unrelated GPU1 answer is a separate backend-dependent correctness failure; no exact numerical root cause is claimed.

Full31 worked with smaller batches in short and real execution, so the earlier crash does not prove the phone cannot offload this model. Equally, successful offload logs do not prove reliable generation. The GPU path needs correctness and realistic-prefill stability before product integration.

Observed thermal status ranged from0 to3 across the experiment. The corrected CPU question stayed at2; default GPU1 ranged2–3; GPU12 no-host stayed at3; the full31 small-batch question stayed at2. These sequential thermal differences limit causal speed comparisons. Read-only checks found low_power=0 and CPU affinity0–7. A full-GPU process observation reported2,201,016KiB PSS, about2.10GiB; the default GPU1 observation reported3,444,778KiB, about3.29GiB. These are point samples with Android GPU-memory accounting, not guaranteed peaks or controlled memory comparisons. No rooted frequency forcing or driver change was attempted.

## Preserved failures, reproducibility and next action

An initial CPU CLI attempt had duplicate BOS and CRLF framing. It was identified, stopped, preserved as invalid, and its dependent GPU arm was never launched. Corrected LF/BOS handling gave923 prompt tokens in each completed real run. The GPU12 count is unavailable because it crashed. Do not score the invalid attempt or infer its latency as a hardware result.

The full protocol, all commands, runtime and model hashes, raw native logs, telemetry, exposed final answers, individual JSON results and manual review records are retained in this folder. Model reasoning text was omitted; counts and output hashes are retained where available. No answer-string matching was used for semantic acceptance. No broad accuracy percentage is defensible from this one supported scenario.

**Decision for this task:** retain the verified CPU6 demo. Do not integrate this Vulkan stack on the evidence obtained. A future compatible-runtime investigation is separate work and would require actual answer correctness, device stability and a measured useful gain before an app change. This follow-up ends here with no further GPU configurations queued.
