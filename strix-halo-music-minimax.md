---
type: Entity
title: MiniMax Music 3 (Text-to-Music) on Strix Halo
description: Running a text-to-music diffusion/LM pipeline on the iGPU through ROCm, with automatic CPU offload so a music model can coexist with the LLM budget.
tags: [music-generation, minimax, rocm, models, strix-halo]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:20:00Z }
created: 2026-12-08
---

# MiniMax Music 3 (Text-to-Music)

[MiniMax Music 3](https://huggingface.co/MiniMaxAI/MiniMax-Music3) generates singing music (vocals plus instrumentation) from a style description and lyrics. It is the one audio-generation model the reference machine ran on the AMD iGPU, set up 2026-08-15/16. Think of it as the audio counterpart of an image model: a diffusion-style pipeline outside llama.cpp, driven by PyTorch, that does not fit the LLM serving stack.

## Why it works on this machine

PyTorch on ROCm presents the iGPU as a CUDA device, so the pipeline runs `device="cuda"` on the Radeon 8060S with no code changes. Two memory strategies matter, because a music pipeline competes with everything else for the same unified RAM:

- `ComponentsManager().enable_auto_cpu_offload(device="cuda")` — components move to the GPU only while they compute.
- `apply_group_offloading(pipe.language_model, offload_type="leaf_level", use_stream=True)` — the language-model backbone streams layer by layer.

The pipeline loads components at `torch.bfloat16`.

## Setup notes

- The model uses the Hugging Face **diffusers ModularPipeline integration**, which was contributed in [diffusers PR #14456](https://github.com/huggingface/diffusers/pull/14456). Until your installed diffusers release includes it, install diffusers from the integration commit rather than a stable wheel.
- Dependencies: pinned `diffusers`, `accelerate`, `transformers`, `soundfile`; the API layer adds `fastapi` and `uvicorn`.
- Point every Hugging Face cache variable (`HF_HOME`, `HF_HUB_CACHE`, `TRANSFORMERS_CACHE`) at your large volume, or downloads fill the home partition.
- The model is public; requests work without a `HF_TOKEN`.

## Serving pattern

The reference machine wraps the pipeline in a small FastAPI service so the model stays warm:

- `POST /v1/audio/speech` with JSON `input` (lyrics with `[Verse]`/`[Chorus]` section markers), `instructions` (genre, BPM, key, vocal description), `seed`, and `audio_duration` (1–300 s); the response is WAV bytes (stereo, 44.1 kHz).
- Run with `uvicorn` as a systemd user service on a dedicated port (the reference machine used `:8010`).
- Expect the **first call after start to take minutes** (component warm-up and compile); later calls run warm. Keep the service alive between uses — and remember it keeps several gigabytes resident until stopped.

## Expectations and warnings

> [!WARNING]
> This pipeline does not report per-generation timings in the reference record, and cold starts are minutes long. Also mind the memory interaction: with an LLM already pinning most of the unified pool, start music generation knowing offload will be doing the heavy lifting. If the big LLM is loaded, expect slower music renders than on an idle machine.

- Input shape that worked: `"Genre: synth-pop. BPM: 110. Key: A minor. Warm female vocal, light harmonies, punchy drums, soft analog bass."` plus two-line verse/chorus lyrics.
- If a rendered clip is empty or garbled, check the audio content assumptions — this is a music model; give it lyrics and a style, not a request for instrumental-only output.

## Related

- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — why offload strategy decides coexistence with the LLM
- [TTS Engines](strix-halo-tts-engines.md) — speech synthesis on the same machine, mostly on CPU
- [ASR Engines and Serving](strix-halo-asr-engines.md) — the input side of audio on this machine
