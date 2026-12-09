---
type: Runbook
title: llama.cpp Flag Playbook for Strix Halo
description: The recommended llama-server flags for the Ryzen AI MAX+ 395, with the measured reason behind each one and the exceptions that break the rules.
tags: [llama.cpp, flags, strix-halo, performance]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:20:00Z }
created: 2026-12-08
---

# llama.cpp Flag Playbook for Strix Halo

These flags come from measured tuning passes on the reference Framework Desktop. Start from them when you add a model, then change one variable at a time.

## The standard set

| Flag | Why | Measured basis |
| --- | --- | --- |
| `-fa on` | Flash attention. Required on Strix Halo to avoid crashes and slowdowns. | kyuz0 toolboxes README; in the tuning pass, enabling the full recommended set took generation from 27.1 → 32.0 tok/s. |
| `-ngl 999` | Offload every layer to the GPU. With 128 GB unified memory there is no reason to leave layers on the CPU. | Platform practice. |
| `--no-mmap` | Memory-mapped I/O on Vulkan with unified memory causes heavy overhead. Skipping it was missing from most model entries in the original config and cost real memory. | RAM use fell from 116 GB to 55 GB across the loaded-model set (2026 tuning pass). One exception, below. |
| `--cache-type-k q8_0 --cache-type-v q8_0` | Quantize the KV cache to 8 bits. Roughly halves KV memory with negligible quality loss; large-context models at F16 KV starved the machine. | MemAvailable rose 9.5 → 70 GB after the full pass. |
| `-b 512 -ub 256` **(Vulkan only)** | Keep the compute batch under the Vulkan ubatch cliff: ubatch above 512 causes a big prompt-processing slowdown on this GPU. | [llama.cpp issue #18725](https://github.com/ggml-org/llama.cpp/issues/18725). |
| `-b 2048 -ub 2048` **(ROCm)** | The ubatch cliff does not apply to the ROCm backend, so ROCm entries use large batches for faster prefill. | Measured during the 2026-05 ROCm migration (+17% to +47% prompt processing vs Vulkan). |
| `--cache-reuse 1` | Reuse the KV prefix across requests with matching prefixes. This is what keeps long agent sessions from re-prefilling a 50k-token prompt on every turn. | Production agent traffic depends on it; isolated decode gain is small, prefix-hit savings are large. |
| `--ctx-size` on purpose | Context costs memory linearly on most models. Set it to what you need, not to the model maximum. | Standard. One exception: models with sparse attention can carry very large context cheaply (see the [Flash-Next page](strix-halo-model-flash-next.md)). |

## The big exception: models with n-gram / PLE tables

Some models (the `qwen4exp` "Next" family) carry a huge auxiliary embedding table — 26–38 GB — that is read sparsely, roughly 2.7 KB per generated token, which is only about 3 MB/s of random reads. For these models the rules invert:

- **Use mmap** for that table (omit `--no-mmap`), so it pages from SSD instead of pinning tens of gigabytes of RAM.
- **Set `-fit off`.** llama.cpp's auto-fit mis-sizes this architecture, and on 100+ GiB models an auto-fit attempt combined with direct I/O can livelock the kernel driver in D-state, which requires a power cycle to recover.

> [!WARNING]
> Forcing `--no-mmap` on an n-gram-table model pins the whole file (up to 111 GB) into RAM and OOMs the machine or leaves only 1–2 GB free. Forgetting `-fit off` risks the kernel livelock described above.

## Sampling defaults worth knowing

- Follow the model card's recommended sampler settings; Unsloth GGUF repos reproduce them on the model page.
- Qwen "thinking-mode" pattern used across this stack: `temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0`. Non-thinking mode: `temperature 0.7, top_p 0.8, presence_penalty 1.5`.
- `--jinja` is required for models whose chat template only works through the embedded Jinja engine. Garbled output or missing special tokens usually means a missing `--jinja`.
- For thinking models, a `--reasoning-budget` cap prevents long agent sessions from spending the entire output budget on thinking tokens and answering with nothing. The reference value is 8192.

## Backend selection rule of thumb

- **New model, first bring-up:** Vulkan/RADV. Simplest path, works with host binaries and most forks.
- **Long-context, time-to-first-token sensitive:** ROCm toolbox (faster prefill, tiny decode loss).
- **Flagship large MoE with a huge embedding table:** see the dedicated per-model pages; the engine choice there was decided by measurement, not by the rule of thumb.

## A note on "90+ GB loads"

Loading a 90–100 GB model takes roughly 30 seconds (gufo) to 90 seconds (llama.cpp paths) on NVMe. Plan cold-load time into any script that swaps models, and never load two models of that class at the same time on a 128 GB machine.

## Related

- [The Reference Inference Stack](strix-halo-inference-stack.md) — where these flags live in the model config
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — why the load-behavior flags matter on 128 GB
