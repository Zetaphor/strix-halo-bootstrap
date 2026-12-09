# Strix Halo Inference Bootstrap

A self-contained document package for running local inference on an AMD Strix Halo workstation — Ryzen AI MAX+ 395, Radeon 8060S iGPU, 128 GB unified memory, Fedora Linux (for example the OneXPlayer ONEXStation Mini).

> **Packaged on 2026-12-08** (America/Chicago), covering measurements and software states compiled through early December 2026. Every benchmark number in the pages carries its own date; this platform's software moves fast, so old numbers are relative guidance, not constants.

The content is distilled from a year of measured setup on an equivalent Framework Desktop with the same APU and 128 GB of unified memory. Experiments became recommendations; failures and edge cases became warnings. Nothing personal is needed to use these pages, and every link between pages stays inside this folder — an agent can ingest the whole bundle as-is.

## Start here

Read [`index.md`](index.md). It gives the reading order, the model table with dated headline results, and the standing warnings.

## What is inside

- **Groundwork** — hardware and unified memory; Fedora setup (GPU clock, `iommu=pt`, kernel-module trap)
- **The stack** — llama-swap on :10080, LiteLLM on :4000, the gufo engine, the llama.cpp flag playbook
- **Operations** — memory budget and swap, the add-a-new-model runbook
- **Models** — Qwen3.8-Flash-Next (flagship), Qwen3.8-27B, Muse Glimmer 30B, Tencent Hy3, Colibri GLM-5.2, Qwen3-4B/8B
- **Topics** — advanced quantization methods, speculative decoding and MTP, the XDNA 2 NPU via Lemonade
- **Audio** — ASR engine comparison and serving runbook, TTS engine comparison, MiniMax Music 3

Image generation is intentionally absent: it was measured only under a setup this machine does not have.

## Caveats

- Numbers were recorded on a Framework Desktop, not the target device; expect equivalent but not identical results.
- Software pins mentioned in the pages (engine versions, container tags, driver behavior) age quickly — re-verify before trusting a pin.
