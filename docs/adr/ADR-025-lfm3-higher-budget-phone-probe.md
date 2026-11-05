# ADR-025: Higher natural-thinking budgets and native phone capacity

Date2026-10-28. Status: owner-authorized diagnostic; no app/runtime promotion.

Owner requested thinking with larger budgets and a physical-phone test. Keep the
earlier21attempt experiment immutable. Its thinking-off contrast terminated faster
but retained material source errors; controls were not run after that quality gate.

New versioned output: artifacts/improvements/lfm3-budget-phone-2026-10-28-0001.
Reuse exact FR12 and NR14 messages/source bundles selected by the actual retriever;
no hand-selected context or source expansion. LFM3 model/template/sampler stay fixed.
Natural thinking is ON; do not claim the unsupported raw reasoning cap is enforced.

Host: two4096TOTAL-output trials, context6144. Only a case exhausting4096 may use
one6144TOTAL-output continuation experiment from the original prompt (context8192).
Maximum4host calls, no automatic retries. Each is a fresh single completion, not
hidden continuation, recursive review or conversation-history implementation.

Phone: Samsung SM-S908B, official b11960 Android arm64 CPU runtime, same GGUF hash.
Two FR12 native trials: original2048output/context3072, then4096/context6144 (or
6144/context8192 if host exhaustion shows the intermediate budget inadequate).
Maximum2phone completions. Record the chosen higher tier explicitly before launch.
CPU4threads, no GPU layers, localhost server with ADB port-forwarding. The native
probe does not include Android UI, Granite retrieval overhead or app lifecycle;
it cannot establish APK readiness or memory available with the full app loaded.

Verify model/runtime hashes on-device, official template render parity, token counts,
EOS/truncation and output settings. Record native decode throughput, wall time,
process peak RSS/HWM/swap, system MemAvailable, battery and thermal snapshots.
Phone mobile data stays ON; this is not an isolated-offline certification. Do not
root, change governors, RAM Plus, drivers, permissions or network settings. Only
stop processes created and PID-verified by the probe, after the completion finishes.
No user screen interaction is required; ordinary device activity remains a possible
latency/thermal confound. Small single runs are descriptive, not a benchmark study.

Separate feasibility (fits/stays stable), responsiveness (actual seconds) and
answer correctness/completeness. A large budget fitting RAM does not establish an
acceptable user wait, and finishing does not establish source fidelity. Sixty seconds
can be used as an explicit exploratory responsiveness reference, not a user-agreed
product requirement. Report measurements without asserting universal comfort.

Relevant harness/transport tests must pass before native calls. Preserve all actual
finals/sources, source-based review and blank independent-review fields. No final
pack creation, app model switch, publication or other paused architecture work.
