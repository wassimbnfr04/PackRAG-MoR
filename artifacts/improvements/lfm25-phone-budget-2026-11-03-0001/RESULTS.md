# Samsung LFM2.5 context benchmark

The SM-S908B ran the pinned LFM2.5 GGUF using the existing standalone Android llama-server on four CPU threads. The benchmark used a synthetic prompt and requested a fixed 128-token decode with EOS ignored. This isolates context processing and does not measure the complete APK path or answer quality.

The 3,072-token tier processed 2,944 input tokens and emitted 128 in 105.3 seconds. Prefill took 93.6 seconds and decoding took 11.6 seconds at 10.94 tokens per second. Sampled peak process RSS was 3,294,548 KiB. The server flagged truncation at the slot boundary and reported 3,071 tokens in the slot at release. Android thermal status rose from 0 to 2. The benchmark stopped under its predeclared thermal and clean completion criteria, so the higher tiers were not measured and no maximum was established.
