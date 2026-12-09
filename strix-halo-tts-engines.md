---
type: Comparison
title: TTS Engines on Strix Halo — Measured Comparison
description: Seven text-to-speech engines benchmarked on the reference machine's CPU and iGPU, ranked by real-time factor, with the surprising finding that the iGPU rarely helps these models.
tags: [tts, speech-synthesis, benchmarking, cpu-inference, strix-halo]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:05:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# TTS Engines on Strix Halo — Measured Comparison

Seven text-to-speech engines were set up and benchmarked on the reference machine between 2026-04 and 2026-11. The headline result: **the fastest useful voices run on the CPU, not the iGPU**, at 20–30× faster than realtime — small TTS models do not need the GPU, and this platform's GPU paths for PyTorch are rough (see the warnings at the end). One engine stands as the chosen route: **BlueTTS (BlueV3 ONNX)**.

Real-time factor (RTF) convention: seconds of compute per second of audio; lower is better. Speed numbers below are best-achieved values on long text (~500 characters) unless noted. Intelligibility was measured by transcribing the audio with the local Qwen3-ASR service and scoring word error (WER); voice *similarity* was always left to a listening pass.

## The ranking (best long-text RTF, CPU unless noted)

| Rank | Engine | RTF (long) | Date | What it is |
| ---: | --- | ---: | --- | --- |
| 1 | KittenTTS 2-pico **int4** (4 MB!) | 0.028 | 2026-11-19 | Tiny ONNX voice; fastest measured on this host |
| 2 | **BlueTTS BlueV3 ONNX** | 0.036 | 2026-11-17 | **Chosen CPU route**; ~0.42 s of compute for 11.7 s of speech |
| 3 | KittenTTS 2-nano int4 | 0.038 | 2026-11-19 | |
| 4 | KittenTTS 0.8-mini / 2-mini int8 | 0.081 / 0.124 | 2026-11-19 | |
| 5 | Reverb-TTS 297M (torch CPU) | 0.13 (4 steps) / 0.20 (8) | 2026-11-20 | Quality tier: cleanest intelligibility of the set |
| 6 | Echo-TTS 2B, 5 steps CPU | 0.55 | 2026-07-22 | Long text only; short text impractical |
| 7 | OmniVoice, 8 steps CPU | 0.56 | 2026-04-09 | Superseded by later entries |
| 8 | VoxCPM2 2B (timesteps 5) | 1.06–1.25 | 2026-04-09 | Roughly realtime on CPU |
| 9 | KittenTTS 2 1.7B (llama.cpp fork) | 1.15 | 2026-11-19 | |
| 10 | Audio8 Preview 0.6B ONNX INT4 | > 1 (1.24) | 2026-08-06 | Voice-cloning mode; not interactive |

For reference, Echo-TTS with a split GPU/CPU pipeline reached 0.52 on long text (2026-07-22) — the best iGPU-assisted number of the set, and still mid-table.

## Recommendation ladder

- **Default: BlueTTS (BlueV3 ONNX, ONNX Runtime CPU, 8 threads).** RTF 0.034–0.053 across all text lengths, 44.1 kHz output, 15 preset voices, 7 languages, and **zero-shot voice cloning from a bare waveform** (no transcript needed, ~0.05–0.08 s style extraction). At 0.4 s of compute per 12 s of audio, a TTS response can stream sentence-by-sentence behind a thinking LLM with no perceptible queue. Cloned voices score in the same intelligibility band as preset voices (2.9–8.6% WER).
- **Fastest possible (robots acceptable): KittenTTS 2-pico int4** — a 4 MB model at RTF 0.028. The wider KittenTTS 2 family is the breadth pick: 115 voices, 20 languages, and expression markup like `[joyful]`, `<laugh>`, `(((emphasis)))`. Caveat: its C++ runtime does not implement raw-audio cloning; cloning needs the torch path.
- **Best intelligibility: Reverb-TTS** (297M, torch CPU). 17 of 19 medium-text test cells scored **0.0% WER**; recommended operating point is int8 weights, 16 threads, 4 steps for bulk work (RTF ≈ 0.13) or 8 steps for the take you keep (RTF ≈ 0.20). Two costs: cloning requires a **word-for-word transcript** of the 3–10 s reference (so plan an ASR pass per new voice), and text must be normalized ("$49" must become "49 dollars" or the model prints "14").
- **Skip for interactive use:** Audio8's cloning mode is slower than realtime; VoxCPM2 at full quality is ~1.6–1.9 RTF on CPU. VoxCPM2 is the highest-fidelity output format (48 kHz) and 30 languages, but budget patience.
- **The 1.7B-class "big voice" is viable but slow on CPU** (~1.1 RTF at 16 threads). If you want flagship voices, accept a queue.

## Setup gotchas that repeat across engines

These are the platform-level traps; each one cost hours somewhere in the seven benches.

> [!WARNING]
> **bf16 can hard-hang the Radeon 8060S.** In a ROCm 7.2 container, Echo-TTS running bf16 hung the GPU outright (a MIOpen workspace allocation), regardless of attention backend; fp16 worked. When a PyTorch job on this iGPU dies uncleanly, suspect bf16 before your code.

- **The iGPU is often not worth it for small TTS.** ggml's Vulkan backend asserts on VoxCPM (a tensor-contiguity bug); ROCm 6.x PyTorch wheels had no `gfx1151` target; a ROCm 7.0 nightly segfaulted; and the one working container route (rocm/pytorch) reached only CPU parity for OmniVoice. Plan CPU-first.
- **Python 3.14 breaks pinned stacks.** Several engines need a 3.11–3.13 interpreter because torch wheels lag the newest Python. Check before creating the venv.
- **Use the distro `uv` (`/usr/bin/uv`).** An older `uv` in `~/.local/bin` cannot parse Fedora's `/etc/uv/uv.toml` and fails dependency resolution with confusing errors.
- **Pin `torch` and `torchaudio` as an ABI-matched pair** (for example 2.9.1 + 2.9.1), or `import torchaudio` dies with "Could not load this library".
- **Use physical cores, not SMT.** A thread sweep on Reverb-TTS measured 16 threads at RTF 0.224 versus 32 threads at 0.473 — SMT cost roughly 2× on this workload.
- **Undisclosed dependencies exist.** BlueTTS uses `resampy` through librosa without declaring it; download the full `onnx/` directory of an ONNX model repo, not just the advertised quick-start files.

## Memory context

None of these engines needs GPU memory, and the small ones are trivial on CPU RAM: KittenTTS pico caches 20 MB and peaks under 1.5 GiB; BlueTTS loads in under a second (~2 GB on disk); Reverb's real footprint is ~3 GiB because its audio codec adds 768 MB on top of the advertised weights. A TTS service therefore coexists with the LLM budget without negotiation — unlike the LLMs themselves. See [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).

## Related

- [ASR Engines](strix-halo-asr-engines.md) — the input side of voice, and the Qwen3-ASR service used to score these outputs
- [MiniMax Music 3](strix-halo-music-minimax.md) — when the audio is music instead of speech
- [Fedora Setup](strix-halo-fedora-setup.md) — environment groundwork
