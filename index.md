---
type: Summary
title: Strix Halo Inference Bootstrap — Document Package
description: A self-contained set of documents for running local LLM, speech, and music inference on an AMD Ryzen AI MAX+ 395 (Strix Halo) 128 GB machine, distilled from measured setup on an equivalent Strix Halo workstation.
tags: [strix-halo, bootstrap, index]
generated: { by: hypha/0.1, at: 2026-12-27T02:42:17Z }
created: 2026-12-08
---

# Strix Halo Inference Bootstrap

This folder is a complete bootstrap for running local LLM, speech, and music inference on a Strix Halo workstation: AMD Ryzen AI MAX+ 395, Radeon 8060S iGPU, 128 GB unified memory, Fedora Linux (for example the OneXPlayer ONEXStation Mini). Every page stands on its own; links between pages stay inside this folder.

The measurements come from an equivalent Strix Halo workstation with the same APU and 128 GB, compiled through December 2026. Numbers are dated per page: this platform's software moves fast, so treat old numbers as relative guidance and re-measure before deciding.

## Read in this order

1. [Strix Halo Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md) — the one fact (shared RAM) that explains everything else.
2. [Fedora Setup for Strix Halo Inference](strix-halo-fedora-setup.md) — the three settings that decide most real-world speed. Do these before downloading models.
3. [The Reference Inference Stack](strix-halo-inference-stack.md) — the target software architecture: llama.cpp in toolboxes, llama-swap, LiteLLM.
4. [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md) — the measured flag set for any model, and the exceptions.
5. [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — where the RAM goes and how to avoid the livelock freeze.
6. [Adding a New Local Model](strix-halo-add-new-model-runbook.md) — the everyday procedure.

Then read per interest: the flagship model page, the other model pages, the topic pages (engine, quantization, speculation, NPU), and the audio pages.

## The models, with headline results

| Model | Page | Headline (measured) |
| --- | --- | --- |
| Qwen3.8-Flash-Next (125B MoE flagship) | [model page](strix-halo-model-flash-next.md) | ~60 tok/s warm decode at 8k–70k depth on gufo 0.38.1 (2026-12-01); ~26–31 tok/s on real llama.cpp agent traffic (2026-09) |
| NemoChonk Nano 95B-A7B (Mistral 5 Nano Preview) | [model page](strix-halo-model-nemochonk-nano.md) | 86.311 tok/s single-stream decode and 3,262.487 tok/s 16K prefill on Crucible v0.59.0 with thinking pinned open; 11.28/12 and 0.92 pass@1 on the recorded benchmark; capacity for 8 sessions at 262K context (2026-12-26) |
| Qwen4-35B-A3B (35B MoE, 3B active) | [model page](strix-halo-model-qwen4-35b-a3b.md) | 101.8 tok/s DFlash2 decode offline; 9 sessions × 15 tok/s at 262K context served together (2026-12-08, gufo 0.41.0); Q6_K does not load |
| Qwen3.8-27B (dense) | [model page](strix-halo-model-qwen38-27b.md) | 9.6 tok/s base, 18 tok/s with MTP depth 2 (2026-08-15) |
| Muse Glimmer 30B | [model page](strix-halo-model-muse-glimmer.md) | ~8.2 tok/s on Vulkan RADV (2026-08-15); no MTP support |
| Tencent Hy3 (Hunyuan 1M, ~100 GB IQ2_M) | [model page](strix-halo-model-tencent-hy3.md) | 10.2–10.5 tok/s baseline; MTP does not fit in 128 GB (2026-07-17) |
| Colibri GLM-5.2 (384 GB, disk-streamed) | [model page](strix-halo-model-colibri-glm52.md) | ~0.4 tok/s; prefill takes tens of seconds (2026-07-16) |
| Qwen3-4B / Qwen3-8B (utility) | [model page](strix-halo-model-qwen3-4b-8b.md) | 9B-class ~15 tok/s solo; most contention-resilient tier (2026-03) |

## Topic pages

- [Gufo Inference Engine](strix-halo-gufo-engine.md) — the Strix-Halo-native engine behind the flagship model: the podman contract, memory model, concurrency, and API quirks.
- [Advanced Quantization and KV-Cache Methods](strix-halo-advanced-quant-methods.md) — ROCmFP4, TurboQuant, and performance forks: what each buys and what it costs in compatibility.
- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md) — when speculation doubles your speed and when it measurably hurts.
- [Lemonade Server and the XDNA 2 NPU](strix-halo-lemonade-npu.md) — the optional second accelerator and its honest performance envelope.
- [Crucible NemoChonk Speed Harness](crucible-bench/README.md) — the isolated reasoning-on speed protocol and its script.

## Audio pages (speech and music)

Speech models are where this machine quietly shines: the fast routes run on the CPU or NPU and leave the whole GPU budget to the LLMs.

- [ASR Engines — Measured Comparison](strix-halo-asr-engines.md) — six speech-to-text routes ranked, and the speed-versus-accuracy lessons from two reversed decisions.
- [tinyASR on Strix Halo](strix-halo-tinyasr.md) — native CPU offline and 320 ms streaming benchmarks, with a thread sweep, WER/CER results, and real-time latency (2026-12-26/27; see the page for exact software, flags, and test conditions).
- [Serving ASR as an OpenAI-Compatible Service](strix-halo-asr-service-runbook.md) — the FastAPI-plus-LiteLLM pattern for putting a speech model behind a stable route, with diarization.
- [TTS Engines — Measured Comparison](strix-halo-tts-engines.md) — seven text-to-speech engines benchmarked; the chosen route runs at 20–30× realtime on CPU.
- [MiniMax Music 3 (Text-to-Music)](strix-halo-music-minimax.md) — a music pipeline on ROCm with CPU offload, served as a warm API.

## Standing warnings (read once, saves hours)

- **Crucible disk budget:** Since v0.57.0 the engine counts the paged cache of every cache identity against one cap and removes stale identity folders itself, so the [cleanup timer](crucible-guard/README.md) is only for v0.56.0 and earlier. The daily write cap is shared across restarts in a ledger file; read `written_today_bytes` and `dropped_write_cap` in the KV pool after a busy day.
- **Abliterated NemoChonk is opt-in per request:** Crucible v0.59.0 serves the stock model and an abliterated variant from one process when the profile passes `--ablate` with the pinned sidecar. A caller behind llama-swap adds `"crucible_ablate": true` to the request body; the `-ablit` model id works only on a direct engine connection, because `useModelName` rewrites routed requests. See [NemoChonk Nano](strix-halo-model-nemochonk-nano.md#abliterated-mode-opt-in).
- **Crucible speed numbers need pinned thinking flags:** Since v0.57.0 the release defaults close thinking early, and the thinking-loop guard cost about 13% decode on v0.57.0 and 0.10% on v0.59.0. The [harness](crucible-bench/README.md) pins `--thinking-answer-room 0 --thinking-loop-guard off` so results stay comparable across versions.
- **The Crucible memory claim counts the engine only:** v0.59.0 lowers the engine allocation below 55 GiB, but the raw GTT counter on a machine with a desktop stays above it, because the desktop shares the counter. Subtract the idle desktop baseline before you compare.
- **tinyASR timing modes differ:** fast mode measures compute RTF; realtime mode schedules 320 ms chunks and includes delivery in wall RTF. See [tinyASR on Strix Halo](strix-halo-tinyasr.md) for the dated conditions.
- Keep the GPU clock forced to `high`; a reboot resets it and silently halves your speed.
- `MemAvailable` is the dashboard gauge; keep its floor above ~2 GB under load, and use a disk swapfile, not zram.
- Never run two ~90 GB models at once on 128 GB.
- Benchmark at your own prompt depth; short-prompt headlines have repeatedly failed to transfer.
