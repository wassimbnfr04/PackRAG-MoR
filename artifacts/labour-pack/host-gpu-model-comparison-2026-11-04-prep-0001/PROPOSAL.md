# GPU model benchmark proposal

Status is prepared for owner review. No model, encoder or GPU inference has started. The proposed downloads and GPU compatibility smoke are pending.

## Hardware and artifacts

The Windows host reports an NVIDIA GeForce RTX 4090 Laptop GPU, 16,376 MiB total VRAM, 16,036 MiB free at inventory, and NVIDIA driver 616.56. Qwen3.5-2B Q4_K_M, LFM3-1.7B QAD-Q4_0, and the LFM2.5 2.6B QAD-Q4_0 reference were rehashed locally. The French development pack is also hash pinned. See assets.json for checkpoint and runtime pins.

Proposed additions are Google Gemma 4 E2B IT QAT Q4_0 text GGUF at about 3.35 GB, Unsloth Ministral 3 3B Reasoning 2512 Q4_K_M text GGUF at about 2.15 GB, and upstream llama.cpp b11960 CUDA 12.4 Windows archives listed at 267 MB and 373 MB. Total transfer is about 6.2 GB. This uses the Ministral Reasoning checkpoint so it can participate in the reasoning-budget comparison. The E2B effective size should not be used to predict its phone footprint.

## Questions and paired design

80 frozen prompts include 62 existing French development questions and 18 new wordings, including six English questions using French evidence. The 80 include 69 supported, four partial, and seven unsupported. Topics cover routine rules, exceptions, comparisons and procedures. The new wordings are source-checked development probes on familiar provisions, with no independent reviewer. Report old and new cohorts and French and English results separately. A perfect English result on six questions would remain preliminary.

All four challengers plus the LFM2.5 reference get the same 80 prompts. The planned main run is 400 generations plus technical preflight. The 80 questions are the comparison units. The matched outputs do not count as extra independent questions.

Use Granite and existing hybrid retrieval once per question on the same French pack. Freeze the ranked output before any answer runs. Use up to six ranked chunks and drop a whole evidence group for every model if any rendered prompt exceeds 2,400 tokens. Preserve mandatory companion groups atomically when present. Record exact source spans, final evidence, ranked recall and all-required coverage. Ground-truth article labels are review data and must never reach retrieval or generation. If no valid prompt can fit, record that failure against every arm. Preserve the existing deployment admission path outside this diagnostic. Test direct quote presentation as a no-generation reference using the same selected passages, and score coverage before interpreting quote-mode usefulness.

Use the shared prompt in system-prompt.txt and each model's verified native template. The prompt preserves the user's language. It uses inline source citations and removes the duplicate QUOTES footer from earlier tests to focus on whether each model can explain. Validate citation IDs and completion separately. Evaluate support against the exact cited text. Use a fixed greedy sampler and no prompt-cache reuse for the primary comparison. This compares the actual checkpoint, quantization and runtime configuration for each arm. Additional vendor-sampler experiments would be separate.

## Context budget and GPU gate

Use a total context of 6,000. Count each model's fully rendered prompt with its native tokenizer and use the largest count in the matched question group. Give every arm that question's same output and reasoning cap. The budget planner computes maximum matched reasoning as 6,000 minus the largest prompt count, minus 1,024 reserved answer tokens and 16 boundary tokens. Reserve includes final completion overhead. Use the model's native stopping behavior. Record actual reasoning tokens, actual final tokens, total emitted, stop reason, and remaining context. Record delimiter overhead separately where possible. Prompt headroom is not an obligation for the model to spend tokens.

After approval, acquire and verify the pins. Launch one model at a time in the same CUDA build with requested full offload. Verify device selection and actual layer offload in runtime logs and capture GPU memory and utilization. For each official template, verify reasoning on, a zero or small cap probe with an actual measured close, and a longer cap probe with a completed final. Check actual prompt and output counts for the full 6,000-token contract. Budget enforcement and reasoning partition differ by template, and the earlier LFM3 raw-completion path failed this check. Treat an unverified cap or failed GPU offload as a preflight failure and resolve it before any scored runs. Record the model path, binary and libraries, template bytes, native request settings, and token partition method. Run no scored arm until all five are comparable.

## Manual review and decision

Assign neutral arm IDs independently per question. Review the answer text and cite-by-cite source support before revealing the model or validator result. Record material errors, direct correctness, completeness, coverage of each asked part, claim support, precision of citations, missing-fact handling and output language. Refusal counts as correct only when the question lacks evidence for every substantive part. A citation or quote can pass structural checks while failing manual review.

Report the overall and cohort clean-pass rates, paired wins and losses against LFM2.5, and uncertainty intervals clustered by related questions or topics where possible. Include every exact output, its source excerpts and the manual reason for the score. Report host latency, throughput, actual reasoning and final tokens, and observed VRAM. A material unsupported statement prevents a clean pass. Recommend a candidate only if it improves manual quality and keeps failure modes and cost acceptable. A GPU host result cannot establish Android readiness.
