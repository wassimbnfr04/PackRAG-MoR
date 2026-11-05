# Samsung higher context benchmark

The pinned LFM2.5 2.6B GGUF ran on the Samsung SM-S908B using a standalone Android llama-server and four CPU threads. The synthetic workload used 6,000 input tokens and forced 128 output tokens, leaving 16 slots free. This measures context processing, not answer quality or the complete APK.

The 6,144 configured context tier completed without truncation. Prefill took 287.215 seconds, decode took 12.605 seconds at 10.076 tokens per second, and request wall time was 299.844 seconds. Android thermal status rose from 1 to 3. The benchmark ended at its severe thermal cutoff. Higher tiers were not started, so 6,144 is the highest verified configured tier and the maximum remains unmeasured. Raw memory samples and server logs are in the 6144 subdirectory.
