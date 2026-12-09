---
type: Entity
title: Qwen3.8-27B on Strix Halo
description: A dense 27B chat model as served on the reference machine — Vulkan toolbox baseline, MTP speculative decoding results, and what to expect from dated benchmarks.
tags: [qwen, models, strix-halo, mtp, benchmarking]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Qwen3.8-27B on Strix Halo

Qwen3.8-27B is the dense mid-size model of this setup: high quality per GB, but bandwidth-bound on Strix Halo, where a 27B dense model streams ~17 GB of weights per token. The main speed lever measured here is **MTP speculative decoding**, which nearly doubled decode throughput.

## How it is served

- File: `Qwen3.8-27B-Q6_K.gguf` (Unsloth quant convention; see <https://unsloth.ai/docs/models/qwen3.8> for upstream run guidance).
- Backend: llama.cpp through llama-swap on **Vulkan (RADV)**. The ROCm toolbox of that era could not always load newer architectures — check your llama.cpp build supports the model before assuming the ROCm path works.
- Cache posture shared across the stack: `--cache-type-k q8_0 --cache-type-v q8_0`, `--cache-reuse 1`, `--no-context-shift`.
- Thinking-trace preservation on Qwen: `--chat-template-kwargs '{"preserve_thinking":true}'`.

## Benchmark results (2026-08-15, Q6_K)

Method: llama-swap endpoint, 1 warmup + 3 measured runs per variant, server restarted between variants, fixed prompt, `max_tokens=256`. **These numbers are more than a year older than the current stack state — treat them as relative guidance.**

| Variant | Mean prompt tok/s | Mean decode tok/s |
| --- | ---: | ---: |
| Base, Vulkan RADV | 26.01 | 9.59 |
| Base, Vulkan AMDVLK | 16.73 | 9.59 |
| **MTP n2, RADV** | 23.90 | **18.01** |
| MTP n5, RADV | 23.43 | 15.16 |

Findings turned into recommendations:

- **Use RADV, not AMDVLK.** Decode was identical and total latency was materially better on RADV.
- **Use the MTP variant with draft depth 2** (`--spec-type draft-mtp --spec-draft-n-max 2`). It gave the best decode of the matrix; depth 5 was slower than depth 2.
- The MTP file is a separate GGUF (`Qwen3.8-27B-MTP-Q6_K.gguf`). MTP heads are extra tensors: an MTP GGUF is not interchangeable with the standard file, and at the time of testing full MTP support lived in a llama.cpp fork rather than mainline — check current mainline status before setting up.

## Faster quant experiments (external, 2026-08)

The [quantization-methods page](strix-halo-advanced-quant-methods.md) records a community deep-dive (julianmb/q38rocm) on this exact model and hardware: stock Q4_K_M baseline 12.27 tok/s, ROCmFP4 weights 14.02 tok/s, and **30.6–36.0 tok/s with ROCmFP4 plus MTP** — a 2.5–2.9× headline. Those are the project's own numbers; they need a custom binary and custom GGUF tensor types, so they are an upgrade path, not a drop-in.

## Practical expectations

Plan on **~9–10 tok/s** for a plain dense 27B and **~18 tok/s** with working MTP at short-to-medium context, and remember the concurrency result from the [stack page](strix-halo-inference-stack.md): a loaded 27B is the first model to drop when memory is tight and the most affected by overlapping requests.

## Related

- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md)
- [Muse Glimmer 30B](strix-halo-model-muse-glimmer.md) — benched in the same matrix
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
