---
type: Entity
title: tinyASR on Strix Halo — Offline and Streaming Benchmarks
description: Native CPU measurements for dkaraush/tinyasr on a 128 GB Strix Halo Fedora workstation, including offline accuracy, streaming RTF, and real-time latency.
tags: [asr, speech-to-text, tinyasr, benchmarking, strix-halo]
generated: { by: hypha/0.1, at: 2026-12-27T02:42:17Z }
stale_after: 2027-03-27
sources:
  - id: tinyasr-source
    resource: https://github.com/dkaraush/tinyasr
    title: dkaraush/tinyasr source and model documentation
  - id: tinyasr-models
    resource: https://huggingface.co/TelegramMessenger/TinyASR
    title: TelegramMessenger/TinyASR model files
created: 2026-12-27
---

# tinyASR on Strix Halo — Offline and Streaming Benchmarks

[tinyASR](https://github.com/dkaraush/tinyasr) is a native Rust speech-recognition library with quantized INT4 models. These measurements cover a standalone AMD Ryzen AI MAX+ 395 Strix Halo workstation with a Radeon 8060S iGPU, 128 GB unified memory, 16 CPU cores, and 32 threads running Fedora Linux. The benchmark used the CPU path; the Radeon 8060S iGPU was not used.

The clip labels below are anonymized. The set contains six English clips and one Chinese clip, with 295.450688 seconds of audio in total. It is a small mixed-domain set, not a FLEURS or Common Voice evaluation.

## Test conditions

| Item | Value |
| --- | --- |
| Software | tinyASR 0.1.0, API version 10, Rust 1.100.0 |
| Source | [`39021c5372df3d311c9968583c60331e03ab097b`](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b) |
| Models | `en-es-it-pt.tzf` for six English clips; `zh.tzf` for the Chinese clip; `silero_vad.onnx` |
| Compressed model sizes | 32,201,841 bytes for `en-es-it-pt.tzf`; 37,248,441 bytes for `zh.tzf` |
| Audio conversion | FFmpeg, mono, 16 kHz, little-endian float32 |
| Offline decoding | Full-context `Transcription`, beam width 4, `low_cpu=false`, no context biasing |
| Streaming decoding | `Session`, 320 ms chunks, beam width 4, `low_cpu=false`, no context biasing |
| Final thread count | 8 |
| Metrics | English WER; Chinese CER over Han characters |

Offline and fast-streaming measurements were taken on 2026-12-26. Real-time measurements on the four short clips and Chinese clip were taken on 2026-12-26. Real-time measurements on the two long clips were taken on 2026-12-27.

RTF is compute seconds divided by audio seconds. Wall RTF also includes scheduled real-time delivery and host scheduling delays. Fast-mode RTF is not a latency measurement.

## Offline measurements

The final runs used eight threads. The median corpus RTF over three repeated full-set runs was **0.009197**, or about **109× real time**. The median unweighted mean RTF was **0.007393**. The three corpus RTF values were 0.009197, 0.009377, and 0.009181.

| Clip label | Audio duration | Offline error |
| --- | ---: | ---: |
| `long-en-1` | 118.886 s | 5.73% WER |
| `long-en-2` | 118.886 s | 10.70% WER |
| `short-en-1` | 10.553 s | 14.71% WER |
| `short-en-2` | 8.158 s | 0.00% WER |
| `short-en-3` | 11.192 s | 5.56% WER |
| `short-en-4` | 14.975 s | 4.55% WER |
| `zh-1` | 12.800 s | 3.39% CER |

The unweighted mean across the six English clips was **6.87% WER**. The Chinese clip scored **3.39% CER**, with two edits in 59 reference characters.

### Thread sweep

Each row was one full pass over the same seven clips on 2026-12-26, with beam width 4 and no context biasing. Transcript text and scores were identical at every thread count.

| Threads | Corpus RTF | Mean RTF |
| ---: | ---: | ---: |
| 1 | 0.02705 | 0.01989 |
| 2 | 0.01562 | 0.01186 |
| 4 | 0.01012 | 0.00818 |
| **8** | **0.00928** | **0.00754** |
| 16 | 0.01169 | 0.00902 |

Eight threads gave the best corpus RTF. Sixteen threads was slower, so the final runs used eight.

## Streaming measurements

Fast streaming used all seven clips. It measured **7.70% mean English WER** and **3.39% Chinese CER**, with corpus RTF **0.08843**, or about **11.3× real time**. It produced 820 non-empty partial updates.

Real-time streaming used the same seven clips and produced identical transcripts to fast streaming. Its compute corpus RTF was **0.08766**. Its wall corpus RTF was **1.0027**, including scheduled audio delivery. The median first-partial lag was **12.9 ms**, and the median final lag was **96.2 ms**. The largest final lag was **327.2 ms**.

| Clip label | Streaming error | First partial lag | Final lag |
| --- | ---: | ---: | ---: |
| `long-en-1` | 7.34% WER | 11.6 ms | 101.0 ms |
| `long-en-2` | 14.07% WER | 7.3 ms | 37.7 ms |
| `short-en-1` | 14.71% WER | 12.8 ms | 96.2 ms |
| `short-en-2` | 0.00% WER | 12.9 ms | 53.8 ms |
| `short-en-3` | 5.56% WER | 14.3 ms | 104.4 ms |
| `short-en-4` | 4.55% WER | 13.9 ms | 75.3 ms |
| `zh-1` | 3.39% CER | 21.0 ms | 327.2 ms |

Fast and real-time modes produced the same accuracy on this set. Real-time mode adds scheduled delivery; it does not make the streaming decoder as compute-efficient as offline full-context decoding.

## Setup and caveats

- The native harness needs Rust, Cargo, and FFmpeg. It does not need a Python machine-learning runtime or a GPU.
- The benchmark did not test hotword context biasing, speaker diarization, or a network service.
- Streaming latency depends on chunk delivery, host load, and the audio duration. Measure on the target machine before choosing a latency threshold.
- The English normalization lowercases text, removes punctuation and apostrophes, and removes commas between digits. Chinese CER uses Han characters only. Do not combine English WER and Chinese CER into one score.
- The small clip set can show relative behavior, but absolute error rates depend on the audio and reference transcripts.
- The upstream crate declares the GPL-3.0-or-later license. Review the license before redistributing a modified product.

## Tooling

The clean native harness and generic benchmark driver are in [tinyasr-bench](tinyasr-bench/README.md). The driver fetches public models at the recorded commit and accepts user-supplied audio and reference transcripts. It does not include audio or transcripts.

## Related

- [ASR Engines — Measured Comparison](strix-halo-asr-engines.md)
- [Fedora Setup for Strix Halo Inference](strix-halo-fedora-setup.md)
