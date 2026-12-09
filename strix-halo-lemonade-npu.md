---
type: Runbook
title: Lemonade Server and the XDNA 2 NPU (Optional)
description: The Strix Halo's second accelerator — what it takes to enable the NPU on Fedora, and the measured cases where it beats or loses to the iGPU.
tags: [npu, xdna, lemonade, strix-halo]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:20:00Z }
created: 2026-12-08
---

# Lemonade Server and the XDNA 2 NPU

Every Ryzen AI MAX+ 395 contains a third compute engine besides CPU and GPU: the **XDNA 2 NPU**. On the reference machine it works, but it took deliberate setup, and it complements the iGPU rather than replacing it. Treat this as the optional chapter of the bootstrap — do the GPU path first.

## Enabling the NPU (Fedora, measured 2026)

1. **IOMMU must be enabled.** With `amd_iommu=off` in the kernel command line, the NPU is never detected — `/dev/accel/` does not appear. Use `iommu=pt` (passthrough), which is also the GPU-recommended setting. See [Fedora Setup](strix-halo-fedora-setup.md).
2. **The in-tree driver may be too old.** On the tested kernels (6.18/6.19 series), the stock `amdxdna` driver did not support the shipped NPU firmware protocol (7.2), so it probed and failed. The fix was building AMD's [`xdna-driver`](https://github.com/amd/xdna-driver) from source (XRT RPMs plus a DKMS module), then rebooting. Check whether your current Fedora kernel's `amdxdna` supports your firmware before building anything.
3. **Raise the memlock limit** for the driver (unlimited via a limits drop-in).
4. Verification: `flm validate` should report `/dev/accel/accel0`, firmware version, and `amdxdna`.
5. Install **[Lemonade Server](https://lemonade-server.ai/)** — the AMD-side model manager and OpenAI-compatible endpoint that drives the NPU. It can also wrap a custom llama.cpp binary with under 3% overhead, so it doubles as a simple GPU front-end.

> [!WARNING]
> The kernel-upgrade trap cuts both ways here: the same missing-`amdgpu`-module problem described in [Fedora Setup](strix-halo-fedora-setup.md) once made a *GPU* speech-recognition service silently run on CPU while the NPU was fine. After every kernel update, check both accelerators before trusting benchmarks.

## What the NPU is good at (measured head-to-head, 2026)

An 8B-class Qwen on the NPU versus a 9B-class model on the iGPU through llama.cpp/Vulkan, three prompts × three runs:

| Metric | iGPU (Vulkan) | NPU | Winner |
| --- | --- | --- | --- |
| Time to first token | 5.12 s | 2.22 s | **NPU, 2.3×** |
| Sustained decode | 19.7 tok/s | 8.2 tok/s | **GPU, 2.4×** |

Whisper transcription ran at comparable speed on either (NPU ~20% faster on a short clip, GPU ~20% faster on a 40-second clip).

**Running both at once is practical.** With the NPU and GPU serving simultaneously, the NPU lost only 5.8% decode speed and the GPU lost 14.1%, while total wall time for an interleaved request mix improved 1.42×. The contention comes from shared memory bandwidth during prefill (time-to-first-token rose 15–19% on both).

## Recommendation

- Default: everything on the iGPU through llama-swap/LiteLLM, as in [The Reference Inference Stack](strix-halo-inference-stack.md).
- The NPU earns its keep as a **second lane for small, latency-insensitive or steady-stream jobs** — speech recognition, embeddings, a background 4–8B summarizer — where its low contention and fast first token help and its lower decode ceiling does not matter.
- Do not plan your big-model budget around the NPU: the flagship models in this package all run on the GPU side.

## Related

- [Fedora Setup](strix-halo-fedora-setup.md) — the IOMMU and kernel-module groundwork
- [Strix Halo Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md) — why contention shows up as bandwidth
- [ASR Engines](strix-halo-asr-engines.md) — Whisper on the NPU is the ASR route that uses this accelerator
