---
type: Entity
title: Gufo Inference Engine on Strix Halo
description: The vertical Strix Halo engine that serves the flagship model on the reference machine — what it is, the exact podman contract that makes it run, and its API quirks.
tags: [gufo, inference-engine, strix-halo, podman, rocm]
generated: { by: dsh/0.2.1-rc.5, at: 2026-12-09T16:35:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Gufo Inference Engine

**Gufo** (<https://github.com/gufo-org/gufo>) is a local inference engine built specifically for AMD Strix Halo (`gfx1151`). It is not a llama.cpp derivative: a single executable with compiled-in kernels, chat templates, and tokenizers, on a HIP backend pinned to ROCm 7.2.3. It borrows scheduling ideas from vLLM and treats concurrent requests, cancellation, and prompt caching as first-class workloads.

On the reference machine it has served the flagship [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) as the default backend since 2026-09-25, because the first A/B (2026-09-24) measured **2.4–3.7× faster cold prefill** than the best llama.cpp route at 8k–70k context, with comparable warm decode and a ~30 s load. As of 2026-12-08 the production pin is `ghcr.io/gufo-org/toolboxes/gufo-runtime:0.41.0` (accepted the same day, with all functional checks green), and warm decode at production depth sits at **~60 tok/s** — the fastest numbers measured on this hardware. Release 0.41.0 also carries day-0 support for [Qwen4-35B-A3B](strix-halo-model-qwen4-35b-a3b.md), benchmarked on that date.

## Running it: the container contract

Gufo runs as a plain `podman run` of the prebuilt image. Toolbx and Distrobox do not work. These flags are not optional — each one closes a measured failure:

```bash
podman run --name gufo-flash-next \
  --userns=keep-id:uid=1000,gid=1000 \
  --device /dev/kfd --device /dev/dri \
  --group-add keep-groups \
  --security-opt label=disable \
  --ipc=host \
  --ulimit memlock=-1 \
  -p 10090:10090 \
  -v /path/to/models/Qwen3.8-Flash-Next-gufo:/models:ro \
  ghcr.io/gufo-org/toolboxes/gufo-runtime:0.41.0 \
  gufo serve --host 0.0.0.0 --port 10090 --sessions 2 llm \
    --model /models/UD-Q4_K_XL/Qwen3.8-Flash-Next-UD-Q4_K_XL-00001-of-00004.gguf \
    --mtp-model /models/MTP/mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf \
    --speculative mtp --context 262144 \
    --served-model-name qwen3.8-flash-next-gufo
```

| Flag | What breaks without it |
| --- | --- |
| `--security-opt label=disable` | SELinux labeling interferes with KFD/HSA memory ops; every load dies at the first HIP dispatch. |
| `--ipc=host` | HSA queue setup in a private IPC namespace trips `AMDKFD_IOC_UNMAP_MEMORY_FROM_GPU → -EBUSY`. Both flags were validated together 2026-09-25; environment-variable workarounds do not fix it. |
| `--ulimit memlock=-1` | The engine pins tens of gigabytes of host memory for GPU registration. |
| `--network=host` (in the llama-swap deployment) | llama-swap is written in Go and dials `localhost` IPv6-first; rootless podman's IPv4-only port forwarder accepts the `[::1]` dial and resets it, so every POST proxied returned 502. Host networking removed the forwarder. |

In the llama-swap deployment the serve command adds `--max-pending-per-client 8`, `--reasoning-effort medium`, sampling flags, and `--log-progress`. One CLI trap: `--max-pending-per-client` belongs to the `llm` subcommand and **must come after** `llm`.

**Teardown:** llama-swap stops the container with `podman rm -f` (not a graceful stop). Gufo pins ~91 GiB of registered host memory and ignores SIGTERM for more than 10 seconds, so a slow teardown overlaps the next model's page-cache fill; that overlap once OOM-killed the reference host and forced a physical reboot (2026-09-25).

## Memory model

`device_used ≈ 86.5 GiB (weights) + sessions × (context × ~28 KiB)`. The budget product is **sessions × context**: two sessions at 131k cost what one session at 262k costs. Each additional 262k session reserves about 6.9 GiB. At the current pin and config the engine holds ~95.2 GiB of device memory with ~16.7 GiB of host memory left at load — see [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) for why that margin needs a disk swapfile, not zram.

> [!WARNING]
> The 2026-09-25 freeze. With `--sessions 2 --context 262144` on a host whose only swap was RAM-backed zram, gufo pinned 98+ GiB of GTT, one 85k-token agent turn pushed `MemAvailable` under 1 GiB, decode collapsed from ~38 to 5.8 tok/s, and the desktop livelocked — the OOM killer never fired because reclaim into RAM-backed swap frees almost nothing. The fix was a disk swapfile plus respecting the sessions × context budget.

## Concurrency behavior

Measured 2026-09-25/27 on the reference machine:

- `--sessions 1` serializes: aggregate throughput stays ~32 tok/s whether 1 or 8 requests are in flight, and time-to-first-token grows from 0.9 s to 20 s.
- `--sessions 2` enables 2-wide batching: ~42 tok/s aggregate, and two concurrent clients both get first tokens in ~1.5 s.
- Extra sessions buy **decode** concurrency only. Two concurrent 30k-token prefills each take as long as one would alone.
- Admission control groups by client socket IP. All traffic that arrives through llama-swap shares one peer IP, so `--max-pending-per-client` (default 4, deployed 8) queues or 429s bursts even when a session is free.

## API quirks worth knowing

- **Model id is validated.** The `model` field in a request must equal `--served-model-name` exactly, or the engine answers 404 `model_not_found`. llama.cpp ignores the field, so this surprises people.
- **The 128-tool cap is retired** but affects older pins: before v0.26.0 (2026-11), a request with more than 128 entries in `tools` got `400 invalid_tools`. Agent harnesses with many MCP tools hit this; LiteLLM re-wraps the message with its own prefix, which makes it easy to blame the wrong layer.
- **No custom chat templates.** Gufo validates the embedded template hash and rejects `--chat-template-file` style overrides.
- **`/v1/responses` specifics:** reasoning arrives on the `summary_text` channel only; `max_output_tokens` is required instead of `max_tokens` (since 0.8.0); the `stop` field is rejected. If your client shows no thinking output, check it is reading the summary channel.
- **Vision takes base64 PNG or JPEG only** — a WebP data URL gets a 400.
- **No reasoning-token budget** equivalent to llama.cpp's `--reasoning-budget`; instead pin `--reasoning-effort` (the reference profile uses `medium`, because the compiled template defaults thinking effort to `xhigh`).

## Pin discipline (what a year of benches looked like)

The reference machine benches every gufo release against the pinned one with a fixed 8-cell matrix (8k/32k/55k/70k × code/agentic) before accepting it. The pattern across 2026-10 through 2026-12 is instructive: releases 0.14.0 through 0.27.0 were **rejected** for decode regressions at production depth (55k code prompts lost 10–19%) or memory growth, while 0.32.0 onward were accepted and delivered large gains (0.32.0: +25% mean decode and the tool-cap retirement; 0.36.0: −8 GiB device memory; 0.38.1: +7% decode). Headline "average speedup" numbers were repeatedly wrong for real workloads — benchmark at *your* prompt depth before you re-pin.

## Related

- [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) — the model gufo serves on this machine
- [Qwen4-35B-A3B](strix-halo-model-qwen4-35b-a3b.md) — the second model on this engine, with the 0.41.0 benchmark and session-capacity ladder
- [The Reference Inference Stack](strix-halo-inference-stack.md) — how llama-swap and LiteLLM wrap it
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — why the freeze happened and how to avoid it
