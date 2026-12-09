---
type: Entity
title: Muse Glimmer 30B on Strix Halo
description: A 30B-class model brought up on the reference machine in 2026-08 — Vulkan toolbox result, no MTP support, and one stability finding.
tags: [muse-glimmer, models, strix-halo, benchmarking]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Muse Glimmer 30B on Strix Halo

Muse Glimmer 30B was added to the reference machine in August 2026 and benchmarked in the same matrix as [Qwen3.8-27B](strix-halo-model-qwen38-27b.md). Upstream run guidance: <https://unsloth.ai/docs/models/muse-glimmer>.

## How it is served

- File: `Muse-Glimmer-30B-UD-Q6_K_XL.gguf` (Unsloth UD quant).
- Backend: llama.cpp through llama-swap on **Vulkan (RADV)**. The ROCm toolbox build of the time could not load it at all — `unknown model architecture: muse-glimmer`. When you bring this model up, confirm your llama.cpp version recognizes the architecture first; expect to need a recent build, and expect Vulkan to be the working path if ROCm lags.

## Benchmark results (2026-08-15)

Same method as the Qwen matrix: 1 warmup + 3 measured runs, fixed prompt. **Dated numbers — re-measure before relying on them.**

| Variant | Mean prompt tok/s | Mean decode tok/s |
| --- | ---: | ---: |
| Base, Vulkan RADV | 20.56 | 8.19 |
| Base, Vulkan AMDVLK | 17.85 | 8.29 |

Recommendations:

- **Use RADV.** AMDVLK matched it on decode and lost on prompt processing.
- **MTP was not available** for this model at test time; treat speculative decoding as unsupported here unless a newer build changes that.
- **Stability caveat:** one long RADV run series included an intermittent crash and restart, bad enough that the base run was repeated to get clean numbers. Keep expectations for marathon unattended runs tempered until you have verified stability yourself.

## Practical expectations

Expect roughly **8 tok/s decode** and low-20s prompt-processing speed at 32K-class context on the Q6_K file, in line with what a ~22 GB model gets through ~218 GB/s of unified memory.

## Related

- [Qwen3.8-27B](strix-halo-model-qwen38-27b.md)
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
