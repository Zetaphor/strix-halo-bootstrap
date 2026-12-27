---
type: Comparison
title: ASR Engines on Strix Halo — Measured Comparison
description: Six speech-to-text routes measured on the Strix Halo workstation — Whisper on the NPU or iGPU, Qwen3-ASR int4 on CPU, and three tiny CPU models — with speed, accuracy, and streaming lessons.
tags: [asr, speech-to-text, whisper, qwen3-asr, tinyasr, benchmarking, strix-halo]
generated: { by: hypha/0.1, at: 2026-12-27T02:42:17Z }
stale_after: 2027-03-27
created: 2026-12-08
---

# ASR Engines on Strix Halo — Measured Comparison

Speech recognition on this machine has one guiding principle: **run ASR on the CPU (or NPU), not the iGPU.** The iGPU and its unified memory are the scarce resource for LLMs (see [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md)), and modern small ASR models are fast enough on the 16 CPU cores. Every route below keeps zero or nearly zero GPU memory pinned.

Real-time factor (RTF) convention: seconds of compute per second of audio. RTF 0.2 means 5× faster than realtime. All numbers dated 2026-04 through 2026-12. Accuracy comparisons use a fixed speech clip set (a stable set of clips replayed through every route); absolute word-error-rate (WER) numbers are specific to that material.

## The routes, measured

| Route | Runs on | Footprint | Speed | Accuracy / languages |
| --- | --- | --- | --- | --- |
| **Whisper Large-v3-Turbo** (Lemonade) | NPU or iGPU/Vulkan | NPU: zero RAM-GTT | Short clip 0.78 s (9.8× RT) on NPU; 41 s clip 1.87 s (21.9× RT) on iGPU (2026-06) | Good multilingual generalist; timestamps |
| **Qwen3-ASR-1.7B int4** (ONNX Runtime) | CPU only | ~4.7 GiB RAM, ~13 GB disk | Warm dictation RTF ~0.18 (~5× RT); mean 0.409 over a long-clip set (2026-09) | Best quality of the set: ~7% WER on the reference clip set; 30 languages + 22 Chinese dialects |
| **Oído tinyasr** (Conformer-CTC small, int8 C engine) | CPU only | ~60 MB | Warm RTF ~0.03 (~4× faster than the Qwen route) (2026-10) | Roughly 2× the Qwen route's WER; English/Spanish only |
| **tinyASR INT4 0.1.0 / API 10** (source `39021c5`) | CPU only | 30.7 / 35.5 MiB compressed models | Offline median RTF 0.0092 (~109× RT); fast streaming RTF 0.0884 (~11.3× RT); real-time wall RTF 1.0027 (2026-12-26/27) | 6.87% offline and 7.70% streaming English WER; 3.39% Chinese CER; see conditions below |
| **NVIDIA conformer-CTC small** (NeMo) | CPU only | ~49 MB checkpoint | Warm RTF 0.088 (11.3× RT) (2026) | Weak: 39.4% WER on a 10.5 s test clip — fast, not smart |
| **Parakeet Redux** (1.58-bit ternary 0.6B TDT) | CPU only (2 threads) | 178 MB | 113× realtime published on 8 Zen 5 cores (AVX-512 VNNI path) (2026-11, vendor numbers, not locally re-run) | ~6.55% average clean English WER (vendor benchmark); 25 languages, European + ru/uk, no Chinese; word timestamps; built-in VAD |

**tinyASR measurement conditions:** tinyASR 0.1.0, API version 10, Rust 1.100.0, and source commit `39021c5372df3d311c9968583c60331e03ab097b`; beam width 4, eight threads, mono 16 kHz float32 audio, `low_cpu=false`, and no context biasing. Streaming used 320 ms chunks. Offline and fast-streaming results are dated 2026-12-26; real-time long-clip results are dated 2026-12-27. See the [tinyASR measurement page](strix-halo-tinyasr.md) for per-clip results and latency.

Whisper also runs on the iGPU through whisper.cpp; during one incident it was discovered silently running on CPU because the GPU driver had not loaded — the symptom is a transcription that takes tens of seconds instead of two.

## The lessons, in the order they were learned

1. **The tiny-route trade was tried and reversed twice.** A ~60 MB Conformer route (Oído) became the default dictation engine on 2026-10-02 because it is 4× faster than Qwen3-ASR with no memory cost — and was retired two days later because ~2× WER on proper nouns stopped being acceptable. Parakeet Redux (2026-11 analysis) is the same trade at better accuracy: order-of-magnitude faster, no long-form memory growth, but **no hotword context, no language forcing, no non-European languages**. Recommendation: default to Qwen3-ASR for quality-sensitive dictation; use a tiny route only when footprint and cold start dominate.
2. **The three capabilities that decide the choice are not speed.** Hotword/context prompts ("this is a vocabulary of names"), language forcing, and multilingual coverage are exactly what the small connectionist models lack, and exactly what Qwen3-ASR provides. If you ever transcribe proper nouns or mixed languages, buy these capabilities up front.
3. **CPU ASR is a unified-memory freebie.** The Qwen3-ASR int4 service holds ~4.7 GiB of ordinary RAM and touches no GPU at all, so it coexists with a 95 GB LLM without negotiation.
4. **Watch long-form behavior.** The int4 ONNX decoder grew ~8 GiB of memory on long clips that it never returned; the operating rule became "chunk or restart after long-form batches." Parakeet Redux avoids the hazard structurally (its own VAD head segments into ≤30 s chunks).
5. **Quantization is cheap here.** int4 weights cost only +0.41 percentage points of WER versus FP32 on a standard benchmark set (4.20% vs 3.79%) — if you want quality, Qwen3-ASR int4 is a safe, small-memory choice.

## Recommendation ladder

- **Quality / multilingual / dictation with vocabulary:** Qwen3-ASR-1.7B int4 on CPU, served behind an OpenAI-compatible endpoint. See [the service runbook](strix-halo-asr-service-runbook.md).
- **Fast English transcription with zero GPU or RAM pressure:** Whisper Large-v3-Turbo on the NPU via Lemonade (see [Lemonade NPU](strix-halo-lemonade-npu.md)) — but note the NPU needs the setup described there.
- **Speaker-labeled meetings:** the diarization pipeline (Whisper timestamps + pyannote on CPU) — covered in the [service runbook](strix-halo-asr-service-runbook.md).
- **Low-footprint streaming:** tinyASR is a CPU-only option when a small INT4 model and partial streaming output matter. Its measured streaming error was higher than offline on this set, and context biasing was not tested.
- **Do not choose** the small English CTC models (NVIDIA conformer small, Oído) for quality work; the measured WER does not compete with Qwen3-ASR.

## Related

- [tinyASR on Strix Halo](strix-halo-tinyasr.md) — offline and streaming measurements, thread sweep, and latency
- [Lemonade Server and the XDNA 2 NPU](strix-halo-lemonade-npu.md) — the Whisper-on-NPU route
- [Fedora Setup](strix-halo-fedora-setup.md) — the missing-`amdgpu` symptom that made "GPU" transcription run on CPU
- [TTS Engines](strix-halo-tts-engines.md) — the output side of voice
