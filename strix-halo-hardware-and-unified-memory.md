---
type: Concept
title: Strix Halo Hardware and Unified Memory
description: How the AMD Ryzen AI MAX+ 395 and its 128 GB unified memory behave during LLM inference, and what that means for the ONEXStation Mini.
tags: [strix-halo, hardware, unified-memory, gtt]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
created: 2026-12-08
---

# Strix Halo Hardware and Unified Memory

This machine class — the AMD Ryzen AI MAX+ 395 ("Strix Halo") with 128 GB of memory — runs large local LLMs that a normal desktop GPU cannot hold. Everything in this document package follows from one fact: the graphics processor and the processor share the same memory pool.

## The hardware

| Component | Specification |
| --- | --- |
| CPU | AMD Ryzen AI MAX+ 395, 16 cores / 32 threads |
| GPU | Radeon 8060S integrated graphics (RDNA 3.5, gfx1151), up to 40 compute units |
| NPU | AMD XDNA 2 (a separate neural accelerator, off by default; see the [NPU page](strix-halo-lemonade-npu.md)) |
| RAM | 128 GB LPDDR5X, 8-channel, roughly 218 GB/s effective bandwidth |
| Dedicated VRAM | None. The GPU uses the same memory chips as the operating system. |

## Unified memory, explained

A discrete graphics card has its own memory. On Strix Halo, the GPU allocates from the same 128 GB pool as Linux. Inference frameworks see this in three places:

1. **GTT (Graphics Translation Table).** When llama.cpp loads a model onto the GPU, it maps the weights into the GPU's GTT. GTT pages are system RAM. A 90 GB model that "lives on the GPU" actually pins about 90 GB of your 128 GB of RAM, and normal tools like `free` report the machine as nearly full while no single process looks large.
2. **Bandwidth is the ceiling.** Token generation on large models reads most of the weights once per token. At roughly 218 GB/s, a 30 GB model decodes near 7 tok/s before any software overhead. This is why prompt processing (compute-bound) scales with GPU clock while decode speed (bandwidth-bound) barely does.
3. **The operating system competes for the same pool.** A model that uses 100 GB leaves about 25 GB for Linux, the desktop, containers, and the KV cache. Most crashes and freezes documented in this package are memory-budget mistakes, not software bugs. See [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).

## Benchmark provenance

All performance numbers in this package were measured on a **Framework Desktop** with the same Ryzen AI MAX+ 395 and 128 GB configuration, running Fedora Linux. The ONEXStation Mini (OneXPlayer) uses the same APU and the same memory class in a different chassis, so the numbers transfer with two caveats:

- Cooling and power limits differ per chassis, so sustained (long-run) throughput can be somewhat lower or higher.
- BIOS menus differ. Any BIOS setting named here should be looked up by description, not by exact label.

> [!NOTE]
> Numbers in this package are dated. Inference software on this platform moves quickly, so a number from 2026-07 may already be beaten. Each page states the date of its measurements.

## Practical consequences

- Choose model size by **fast-memory budget**, not by 128 GB headline capacity. Plan for roughly 100 GB usable for GPU-resident weights plus KV cache, and keep 20 GB or more for the rest of the system.
- A model can be much larger than RAM if it tolerates streaming part of it from SSD. One production model in this package keeps its largest lookup table in an mmap'd file on disk (see [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md)).
- There is no NVIDIA GPU in this machine. Every engine and flag discussed here targets AMD: Vulkan (Mesa RADV driver) or ROCm (HIP). The community llama.cpp ROCm path needed `HSA_OVERRIDE_GFX_VERSION=11.5.1` on gfx1151 in earlier ROCm releases; current containers set the equivalent internally.
