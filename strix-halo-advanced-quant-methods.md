---
type: Concept
title: Advanced Quantization and KV-Cache Methods for Strix Halo
description: Beyond standard GGUF quants on gfx1151 — ROCmFP4 weight formats, TurboQuant KV cache, and kernel-level performance forks, with what each one costs in compatibility.
tags: [quantization, kv-cache, rocmfp4, turboquant, strix-halo]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
created: 2026-12-08
---

# Advanced Quantization and KV-Cache Methods

Standard Unsloth GGUF quants (UD-Q4_K_XL, UD-Q6_K_XL, Q6_K, Q8_K_XL) are the safe default and serve everything in this package. Beyond them, three community ecosystems exist **specifically for AMD Strix Halo (gfx1151)**, developed on identical hardware. This page records what each one optimizes, the published speedups, and the compatibility price — so your friend can judge them without re-running the experiments. All measurements below date from 2026-08/09.

## 1. Nathanw performance fork — kernel optimization only (recommended first)

<https://github.com/halo-box/strix-llama.cpp> (formerly `Nathanw1014/strix-halo-llamacpp`, migrated in December 2026 into the halo-box consolidation repo, whose stated goal is one fast llama.cpp fork for Strix Halo instead of many competing ones)

A tuned llama.cpp fork that keeps **standard GGUF files and standard KV types** and optimizes the Vulkan compute kernels themselves: a dequant-once flash-attention path (up to 2.66× prefill with quantized KV), f16 KV contiguization (2.69× prefill on one measured case), and DeepSeek-style lightning-indexer kernels.

- Integration cost: **low** — a binary swap. Point llama-swap at the fork's `llama-server`; no file or flag changes. (Exception: n-gram-table models like Flash-Next need their special load flags; see the [model page](strix-halo-model-flash-next.md).)
- Verified independently at 262K context on a 128 GB box: q8_0 KV decodes 65% faster than f16 KV with only 2.6% prefill loss.
- Fork author's KV recommendation: **q4_0 KV for the smallest footprint and fastest decode at depth; q8_0 for a little more quality; f16 only for short prompts.**
- This is also the fork that carried the Flash-Next production route before the gufo switch, with measured 47 tok/s warm decode at 55k context (2026-09-09).

## 2. TurboQuant — KV-cache quantization (medium effort, big context)

<https://github.com/PlunderStruck/rocmfp4-turboquant>

A KV method that applies a random Walsh-Hadamard rotation to attention vectors before quantizing, so quantizing loses precision but not structure (paper: [Zandieh et al. 2025](https://arxiv.org/abs/2504.19874)). It is a **runtime flag** on a custom binary: `--cache-type-k turbo3 --cache-type-v turbo3`. `turbo3` compresses the KV cache about 4.9× versus f16 with a ~1.17% perplexity hit, against 2× for q8_0 at negligible loss.

- Published Strix Halo numbers (Qwen3-Coder-Next 80B Q4_K_M): 41.7 tok/s decode at short context, holding 30.3 tok/s even at 32K context and 13.9 tok/s at 131K.
- Integration cost: **medium** — custom binary (the kyuz0 `rocm-7.2.4-turboquant` toolbox bundles it) plus a flag swap. Upstream llama.cpp does not recognize `turbo3`/`turbo4`.
- Use it when context depth is the problem: ~2.5× more KV headroom versus q8_0 means longer windows or more parallel sessions.

## 3. ROCmFPX / ROCmFP4 — replacement weight formats (highest effort, highest ceiling)

<https://github.com/charlie12345/ROCmFPX>

AMD-specific weight quantizations (3/4/6/8-bit) with custom kernels — this replaces the **weight format itself**, so it composes with TurboQuant KV. Presets include `Q4_0_ROCMFP4_FAST` (4.25 bpw, speed) through `Q8_0_ROCMFPX` (near-lossless), plus a `COHERENT` preset that protects tensors important for JSON and tool calling.

- Published Qwen3.8-27B numbers on this hardware class: stock Q4_K_M 12.27 tok/s → ROCmFP4_FAST 14.02 → **30.6–36.0 tok/s with MTP** (2.5–2.9×). Backend split: HIP gives the best prompt processing; Vulkan gives the best decode and MTP throughput.
- Pre-quantized GGUFs exist (julianmb for Qwen3.8-27B; kingjones777's STRIX_LEAN for Flash-Next at 4.78 bpw with verified 262K context on 128 GB; kingjones30's quant lab has ~55 models with benchmarks).
- Integration cost: **high** — custom binary **and** custom GGUF tensor types that Ollama, LM Studio, and upstream llama.cpp will not load. (The halo-box consolidation fork, [section 1](#1-nathanw-performance-fork--kernel-optimization-only-recommended-first), now loads the ROCmFPx types in-tree, so the custom-binary requirement is shrinking.) Enabling full ROCm memory needs `GGML_HIP_ENABLE_UNIFIED_MEMORY=1`, and on 100+ GiB models keep `-fit off`: auto-fit plus direct I/O once livelocked the kernel driver (power-cycle required).
- Required env on older ROCm builds: `HSA_OVERRIDE_GFX_VERSION=11.5.1` for gfx1151, and put the fork's `build/bin` first in `LD_LIBRARY_PATH` to avoid a soname clash with other llama.cpp builds.

## 4. CIRU v3 Strix Orca — benched and rejected (2026-09-11)

A ROCm-only llama.cpp variant with an external PLE sidecar. On a same-weights A/B it lost to Nathanw clearly — 27.0 vs 47.6 tok/s warm decode at 55k, and 36% vs 76% MTP acceptance. The lesson it teaches: **author-published short-prompt numbers do not transfer to deep, realistic prompts.** Always bench at your own prompt depth.

## Which to choose

| If the problem is… | Reach for |
| --- | --- |
| Everything, simply | Nathanw fork (drop-in, standard files) |
| Deep context / KV memory | TurboQuant (`turbo3`) |
| Maximum decode speed, and you accept a custom binary and files | ROCmFP4 + TurboQuant + MTP |
| A model that does not load on these | Standard Unsloth UD quants — still the default for good reason |

Before adopting any of them for daily use, validate quality, not just speed: run a perplexity or eval benchmark, test JSON/tool-calling output specifically, and do a needle-in-haystack check at deep context (especially with TurboQuant).

## Related

- [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) — the model where these forks were fought over
- [Qwen3.8-27B](strix-halo-model-qwen38-27b.md) — the ROCmFP4 showcase model
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
