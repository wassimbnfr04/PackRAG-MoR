# ADR-026: Measure CPU and Vulkan phone capability before choosing offload

2026-10-28. Owner requested effective CPU/GPU utilization for phone inference.
The official b11960 Android CPU archive reports no GPU devices and contains no
Vulkan backend. This is a build capability limitation, not proof the Samsung has
no usable GPU. Board universal9925/Samsung Exynos game driver observed directly.

Build only an isolated dynamically loaded ggml-vulkan plugin from the EXACT same
b11960 commit as the official CPU runtime. Preserve upstream source; pin Vulkan
and SPIR-V headers/toolchain/build commands and hashes. No production or Android
APK pin changes. Discover the actual device before claiming support. Load the
plugin through GGML_BACKEND_PATH with the original CPU libraries available.

Gate: plugin compiles, loads, reports an actual compatible GPU; same GGUF loads;
runtime logs confirm actual offload; finite/native output contracts work. A Vulkan
driver/operation incompatibility is an experimental failure to record, not a reason
to silently claim GPU use, root the phone or install a different system driver.

If supported, run a small same-prompt256-emitted-token throughput comparison:
CPU4threads, CPU8threads, and CPU4+GPU offload. Fourth probe is CPU8+GPU if full
offload succeeds and is competitive; otherwise partial offload is allowed only
if full offload fails or is slower. Maximum4microbench completions, then at
most1full4096-token question for the fastest stable candidate. Short benchmark
output is NOT an answer-quality test; discard all reasoning text and retain only
token/throughput/memory/thermal metadata. Do not use it as a completed RAG answer.

Record actual GPU offload and measurable CPU/memory/thermal behavior, without
claiming unobservable utilization percentages. Highest occupancy is not the
acceptance criterion: select lower observed latency/higher throughput with stable
memory/thermal behavior and intact native contracts. Phone CPU/GPU share resources;
any explanation of memory-bandwidth/thermal bottlenecks must be identified as an
inference unless directly measured. Keep source-fidelity failures open. A faster
backend does not qualify LFM3 or establish full-app performance.
