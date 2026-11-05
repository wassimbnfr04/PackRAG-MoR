# Samsung 10,000-token benchmark

The pinned LFM2.5 2.6B model completed 9,872 synthetic input tokens and 128 forced output tokens without truncation. The standalone Android llama-server used four CPU threads and a configured context of 10,016, leaving 16 slots unused. Prefill took 698.020 seconds and decode took 21.650 seconds at 5.866 tokens per second. Request wall time was 719.718 seconds. Android thermal status rose from 1 to 3. The 10016 directory contains raw timings, memory samples, and server logs. This run measures the standalone runtime under this workload.
