---
type: Runbook
title: Serving ASR as an OpenAI-Compatible Service
description: The pattern the reference machine uses to serve speech recognition — a standalone FastAPI endpoint beside llama-swap, routed through LiteLLM — with the Qwen3-ASR deployment and a diarization variant.
tags: [asr, runbook, fastapi, litellm, systemd]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:05:00Z }
created: 2026-12-08
---

# Serving ASR as an OpenAI-Compatible Service

ASR engines are not GGUF models, so they do **not** join llama-swap. The pattern that worked on the reference machine: each ASR engine runs as its own small FastAPI service exposing OpenAI-style endpoints on a dedicated port, and LiteLLM gives it a stable route name beside the LLM routes. This page documents that pattern using the Qwen3-ASR deployment (state as of 2026-09 through 2026-11), plus the diarization variant.

## The layout

```
client → LiteLLM :4000 → host.docker.internal:8006 → qwen3-asr-service (FastAPI, ONNX Runtime CPU)
                        → host.docker.internal:8003 → stt-pipeline (diarization) → Lemonade :8002 (Whisper on NPU)
```

Two details make the container hop work:

- The service must bind `0.0.0.0`, not `127.0.0.1`. **`host.docker.internal` resolves to the docker0 bridge gateway (typically `172.17.0.1`), not your LAN IP and not loopback** — a service bound to loopback is invisible to LiteLLM.
- The LiteLLM entry follows the usual shape: `model_name: local/<name>`, `model: openai/<key>`, `api_base: http://host.docker.internal:<port>/v1`, dummy key. Restart LiteLLM after edits with a full `down`/`up` cycle (see [Adding a New Local Model](strix-halo-add-new-model-runbook.md)).

## Deploying the Qwen3-ASR route

1. **Model:** `Qwen/Qwen3-ASR-1.7B-hf` served through the `andrewleech/qwen3-asr-1.7b-onnx` int4 export — ONNX Runtime on CPU, so zero GPU and zero unified-memory GTT. Expect ~4.7 GiB resident and ~13 GB on disk.
2. **Service:** a FastAPI app under systemd (`systemctl --user`), binding `0.0.0.0:8006`, health at `GET /health`.
3. **Endpoint:** `POST /v1/audio/transcriptions` accepts `file` (wav/mp3/ogg/flac/m4a, resampled to 16 kHz mono), `response_format` (`json`, `text`, `verbose_json`), `language` (name, ISO code, or `auto`; default forces one language), and `prompt` (the **hotword vocabulary** — context words that fix proper-noun spellings). Environment variables set server-side defaults for language and prompt.
4. **Validate:**

```bash
curl -s http://localhost:8006/v1/audio/transcriptions \
  -F file=@sample.wav -F response_format=json | python3 -m json.tool
```

5. **Operate:** the honest failure mode is an **empty transcript on non-speech audio** (music, tones) — that is the model's acoustic judgment, not a client bug. And mind the long-form rule from the benchmarks: chunk or restart the service after long batches, because the int4 decoder grew ~8 GiB on long clips without returning it.

> [!WARNING]
> Do not leave ASR services enabled-at-boot unless they are the production route. On the reference machine a retired-but-enabled ASR unit was found holding ~7 GiB of swap months later (2026-11-21), kept alive only by occasional benchmark use. Rule of thumb: `start` for a work session, do not `enable`, unless the route is live traffic.

## Variant: speaker diarization on top of Whisper

The reference machine also ran a composite service (`:8003`) that returns speaker-labeled transcripts:

- Whisper (Large-v3-Turbo) transcribes with word timestamps on the **NPU** via Lemonade (`:8002`, see [Lemonade NPU](strix-halo-lemonade-npu.md) for the driver setup).
- pyannote `speaker-diarization-3.1` diarizes on CPU **concurrently** with transcription.
- Non-WAV uploads are converted to 16 kHz mono WAV first (pyannote needs WAV; Whisper does not).
- Merge rule: each word timestamp gets the dominant overlapping speaker; any Whisper segment with **zero** overlap with pyannote speech regions is dropped — an implicit voice-activity filter that removes music and noise events.
- Output: `[SPEAKER_00]: ...` prefixed segments through the same OpenAI endpoint.

This composite is the template for any "transcribe + label" feature: keep heavy per-request work concurrent, and put each model where it is cheapest (transcription on the NPU, diarization on CPU).

## Related

- [ASR Engines](strix-halo-asr-engines.md) — which engine to put behind this pattern
- [The Reference Inference Stack](strix-halo-inference-stack.md) — LiteLLM restart semantics
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — why retired services still cost money
