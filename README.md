# Strix Halo Inference Bootstrap

A self-contained document package for running local inference on an AMD Strix Halo workstation — Ryzen AI MAX+ 395, Radeon 8060S iGPU, 128 GB unified memory, Fedora Linux (for example the OneXPlayer ONEXStation Mini).

> **Document package updated 2026-12-27** (UTC), covering measurements and software states compiled through that date. Every benchmark number in the pages carries its own date; this platform's software moves fast, so old numbers are relative guidance, not constants.

The content is distilled from measured setup on an equivalent Strix Halo workstation with the same APU and 128 GB of unified memory. Experiments became recommendations; failures and edge cases became warnings. Nothing personal is needed to use these pages, and every link between pages stays inside this folder — an agent can ingest the whole bundle as-is.

## Start here

Read [`index.md`](index.md). It gives the reading order, the model table with dated headline results, and the standing warnings.

## What is inside

- **Groundwork** — [Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md); [Fedora Setup](strix-halo-fedora-setup.md) (GPU clock, `iommu=pt`, kernel-module trap)
- **The stack** — [The Reference Inference Stack](strix-halo-inference-stack.md) (llama-swap on :10080, LiteLLM on :4000); [Gufo Engine](strix-halo-gufo-engine.md); [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
- **Operations** — [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md); [Adding a New Local Model](strix-halo-add-new-model-runbook.md); [Crucible Speed Harness](crucible-bench/README.md); [Crucible Disk Guard for v0.56.0 and earlier](crucible-guard/README.md)
- **Models** — [Qwen3.8-Flash-Next (flagship)](strix-halo-model-flash-next.md); [NemoChonk Nano (setup and benchmarks)](strix-halo-model-nemochonk-nano.md); [Qwen4-35B-A3B (gufo benchmark)](strix-halo-model-qwen4-35b-a3b.md); [Qwen3.8-27B](strix-halo-model-qwen38-27b.md); [Muse Glimmer 30B](strix-halo-model-muse-glimmer.md); [Tencent Hy3](strix-halo-model-tencent-hy3.md); [Colibri GLM-5.2](strix-halo-model-colibri-glm52.md); [Qwen3-4B/8B](strix-halo-model-qwen3-4b-8b.md)
- **Topics** — [Advanced Quantization Methods](strix-halo-advanced-quant-methods.md); [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md); [Lemonade Server and the XDNA 2 NPU](strix-halo-lemonade-npu.md)
- **Audio** — [ASR Engines](strix-halo-asr-engines.md); [tinyASR Benchmarks](strix-halo-tinyasr.md) and [its standalone harness](tinyasr-bench/README.md); [Serving ASR](strix-halo-asr-service-runbook.md); [TTS Engines](strix-halo-tts-engines.md); [MiniMax Music 3](strix-halo-music-minimax.md)

Image generation is intentionally absent: it was measured only under a setup this machine does not have.

## Caveats

- **Crucible disk usage:** Before v0.57.0 the paged cache could exceed its configured limit across upgrades. Since v0.57.0 the engine counts every cache identity against one cap and removes stale folders itself; the [cleanup timer](crucible-guard/README.md) is for older versions only.
- Numbers were recorded on an equivalent Strix Halo workstation; expect equivalent but not identical results on another machine.
- **tinyASR streaming:** fast-mode RTF measures compute only; realtime mode schedules 320 ms chunks and includes delivery. See [tinyASR Benchmarks](strix-halo-tinyasr.md) for software, flags, dates, and caveats.
- Software pins mentioned in the pages (engine versions, container tags, driver behavior) age quickly — re-verify before trusting a pin.
