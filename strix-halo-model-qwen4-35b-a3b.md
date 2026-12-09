---
type: Entity
title: Qwen4-35B-A3B on 128 GB Strix Halo — Gufo Benchmark and Session Capacity
description: >-
  The full 2026-12-08 benchmark of Qwen4-35B-A3B on gufo 0.41.0: 101.8 tok/s DFlash2
  offline decode at Q4, nine simultaneous sessions holding 15 tok/s each at 262K
  context, the Q6_K quant that refuses to load, and a community fork that wins plain
  decode but cannot serve two concurrent requests.
tags: [qwen, models, strix-halo, gufo, benchmarks, capacity]
generated: { by: dsh/0.2.1-rc.5, at: 2026-12-09T16:30:00Z }
stale_after: 2027-03-09
created: 2026-12-09
---

# Qwen4-35B-A3B on 128 GB Strix Halo

Qwen4-35B-A3B is a 35B-parameter MoE with about 3B active per token, sharing the
`qwen4exp` architecture of the flagship [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md)
in a smaller 2048-hidden shape. Gufo gained day-0 support upstream, and this page carries
the complete measured picture from a dedicated benchmark day on the reference machine
(all other models down, engine at release `0.41.0`): how fast it decodes, how many
simultaneous sessions fit in 128 GB, which quants work, and how the community fork
compares.

| Property | Value |
| --- | --- |
| Architecture | `qwen4exp`, 2048 hidden, 248,320-token vocabulary |
| Parameters | ~35B total, ~3B active per token |
| Context used here | 131,072 and 262,144 tokens |
| Quant benchmarked | Unsloth UD-Q4_K_XL, two shards, ~52.2 GB total |
| Draft heads | MTP sidecar (`mtp-Q8_0`) and DFlash2 drafter (`Q8_0`) |
| Model cards | <https://huggingface.co/mradermacher/Qwen4-35B-A3B-GGUF>, <https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF>, <https://huggingface.co/foobarbif/Qwen4-35B-A3B-DFlash2-GGUF> |

**Headline (measured 2026-12-08, gufo 0.41.0, Q4):** 101.8 tok/s offline decode with
DFlash2 drafting (97.6 with MTP, 59.6 without), 3,764 tok/s prefill at 16K, and a
served capacity of **nine simultaneous sessions at 15 tok/s each at 262K context**
(ten at 128K) when every stream generates at once.

## How the benchmark ran

- Engine `ghcr.io/gufo-org/toolboxes/gufo-runtime:0.41.0` in the standard podman
  contract from the [Gufo Engine page](strix-halo-gufo-engine.md), `--sessions 2
  --context 262144 --max-pending-per-client 8 --max-connections 64`.
- Offline numbers come from `gufo bench` on the engine's built-in benchmark text,
  greedy, `-p 2048,4096,16384 -n 512 -r 3`.
- Served numbers come from an HTTP harness with 1,200-token prompts and 256 new
  tokens, thinking off; the deep test uses a 16,000-token prompt.
- The capacity ladder loads the model with N sessions and fires N requests at once,
  so every session generates in the same step. A level passes when all requests
  complete, the equal share (aggregate ÷ N) stays at or above 15 tok/s, and
  `MemAvailable` stays at or above 12 GiB.
- **Prompt texture caveat:** the engine's benchmark text is code-like prose. The
  upstream README reports higher draft acceptance on its own corpus (served 1-user
  DFlash2 at 134.6 tok/s at 73,728 context). Compare rows only within one prompt set.

## Offline decode and prefill (UD-Q4_K_XL)

| Mode | pp2048 | pp4096 | pp16384 | tg512 |
| --- | --- | --- | --- | --- |
| No speculation | 3,681.9 | 3,694.6 | 3,763.5 | 59.56 |
| MTP (draft 7) | 3,529.3 | 3,509.6 | 3,564.9 | 97.59 |
| DFlash2 | 3,662.2 | 3,684.4 | 3,745.9 | **101.82** |

- Drafting yields 2.21 accepted tokens per step (MTP) and 3.30 (DFlash2) over the
  59.6 tok/s baseline.
- Long-context decode is nearly free: depth 8,192 → 56.95 tok/s, depth 32,768 →
  56.76 tok/s (tg128, no speculation).
- All three modes produce byte-identical greedy output — speculation never changes
  the answer.
- Cold load of the two-shard model takes 6.6–6.8 s.

## Served throughput (`--sessions 2`, 262K context)

Per-request decode mean, tok/s, aggregate in parentheses:

| Mode | 1 session | 2 | 4 | 8 | deep 16K |
| --- | --- | --- | --- | --- | --- |
| DFlash2 | 82.4 (75.1) | 61.9 (102.5) | 61.2 (103.4) | 60.7 (103.9) | 77.2 |
| MTP | **89.8 (81.0)** | 61.4 (102.7) | 58.2 (99.0) | 61.5 (103.1) | **83.6** |
| No speculation | 59.2 (55.3) | 45.0 (79.1) | — | — | 57.1 |

Two readings that matter: **MTP is the fastest adapter at one and two sessions**, while
DFlash2 wins the offline bench; and once the batch reaches width two, both modes
plateau at ~103 tok/s aggregate because decode is memory-bandwidth-bound, not
compute-bound. The plateau is what sets the capacity numbers below.

## Session capacity (the ladder)

DFlash2 drafting, one level at a time; every rung listed passed all three floors.

| N sessions @262K | Aggregate | Each (÷N) | TTFT p50 | MemAvailable end |
| --- | --- | --- | --- | --- |
| 4 | 119.1 | 29.8 | 1.1 s | 71.7 GiB |
| 8 | 148.2 | 18.5 | 2.1 s | 68.4 GiB |
| **9** | 148.8 | **16.5** | 2.2 s | 68.3 GiB |
| 10 | 149.6 | 15.0 | 2.5 s | 67.6 GiB |
| 12 | 142.6 | 11.9 | 3.5 s | 65.1 GiB |
| 16 | 151.7 | 9.5 | 4.0 s | 64.2 GiB |
| 24 | 150.3 | 6.3 | 6.5 s | 59.2 GiB |
| 32 | 163.9 | 5.1 | 9.4 s | 54.3 GiB |
| 40 | 163.4 | 4.1 | 12.7 s | 48.5 GiB |

| N sessions @128K | Aggregate | Each (÷N) | TTFT p50 | MemAvailable end |
| --- | --- | --- | --- | --- |
| **10** | 151.2 | **15.1** | 2.4 s | 68.3 GiB |
| 12 | 144.5 | 12.0 | 3.0 s | 66.1 GiB |
| 16 | 150.1 | 9.4 | 4.1 s | 63.2 GiB |
| 24 | 151.7 | 6.3 | 6.5 s | 58.0 GiB |
| 40 | 164.9 | 4.1 | 12.6 s | 52.5 GiB |
| 48 | 165.2 | 3.4 | 16.3 s | 47.8 GiB |

**The verdict, read both ways:**

- **Equal share (aggregate ÷ N):** the honest number when every friend streams at
  once. **Nine sessions at 262K** (16.5 tok/s each) and **ten at 128K** (15.1) clear
  15 tok/s; ten at 262K lands at 14.96, one percent under, and twelve falls to ~12 at
  both contexts.
- **Turn decode:** the batch width caps at eight, so sessions beyond eight take
  turns. Each active turn keeps 24–27 tok/s to 40 sessions (262K) and 48 sessions
  (128K) — but TTFT p50 grows from 2.2 s at nine sessions to 12.7 s at forty: queue
  wait, not decode speed, is the practical limit.
- **Memory never binds.** The 12 GiB floor never came close: the top rung still had
  ~48.5 GiB free. Per-session physical cost is about 1.3 GiB (40 sessions reached
  56.8 GiB `gpu_device_used`); the KV reserve clamps near 84 GiB because the pool is
  bounded by RAM.

**Operational trap:** gufo's default `--max-connections 16` answers HTTP 503
`connection limit reached` once more than sixteen requests are in flight — it cost a
ladder level before it was raised to 64. Set it explicitly for any load test.

## Q6_K does not run — on any gufo path

Every route that loads `UD-Q6_K_XL` fails before the first token:

- Upstream 0.41.0 bench and serve: `qwen4exp_mmq_moe_vec: unsupported weight type 14`
  → `expert vector pair GEMM failed` (14 = GGML Q6_K).
- The community fork: `tensor per_layer_token_embd.weight has unsupported format Q8_0`.

The upstream fused expert-vector-pair kernel accepts Q4_K, Q5_K, Q5_1 and Q8_0
weights, and accepts Q6_K only as a solo weight; every Q6 file of this model stores
its gate/up expert tensors as Q6_K, so decode-time pairing always rejects them. The Q4
file passes because only its down projections are Q6_K. The Q6 file's `token_embd` is
Q8_0 where Q4 uses BF16, which is the fork's separate objection. Both shards were
verified byte-for-byte against the publisher — the engine rejects the quant, not the
file. The model card's Q6_K row names llama.cpp, vLLM and Strata as runners; gufo is
not among them. **Practical rule: run this model on gufo at Q4 only.**

## The community fork: WojciechLyskawa/gufo-qwen4-35B

The fork (<https://github.com/WojciechLyskawa/gufo-qwen4-35B>) adds a `dmtp` speculative
mode and kernel rewrites. It builds on this machine with three environment fixes:

1. Force-include a header that includes `<hip/hip_runtime.h>` and then undefines
   `__noinline__` — ROCm's `host_defines.h` macro-breaks GCC 16's `<format>`.
2. Add the same `-include` so `src/cache` finds the HIP headers.
3. `-DCMAKE_POSITION_INDEPENDENT_CODE=ON` for the link.

Measured on the same prompts, same host (commit `d33a7e9`):

| Mode | Gufo 0.41.0 | Fork | Delta |
| --- | --- | --- | --- |
| Plain decode (tg512) | 59.56 | 64.06 | **+8%** |
| Plain at depth 8,192 / 32,768 | 56.95 / 56.76 | 61.39 / 60.94 | **+8%** |
| MTP (fork: `--draft-tokens 3`, `GUFO_MTP_VOCAB=65536`) | 97.59 | 85.14 | −12% |
| DFlash2 | 101.82 | ~77 | −25% |
| Prefill pp2048 | 3,682 | 3,022 | −18% |

Three findings disqualify it for production on this machine:

- **Concurrent HTTP is broken.** With `off` or `dflash2`, every request in a
  concurrent level streams one to three tokens and dies:
  `Flash-Next advance failed: unsupported Flash-Next embedding format`
  (`generation_failed`). Levels 2/4/8 complete zero requests; `mtp` survives but runs
  at 40 tok/s per request where upstream runs 61.
- **Its greedy output differs from upstream** (native Q6_K re-encode of routed-down
  weights), and draft acceptance on the benchmark text drops to 46% against upstream's
  71% — the reason its speculative decode loses.
- **Two offline runs aborted** with `device copy out of bounds` in `gdn-chain`; a
  re-run of the same command passed, so the failure is intermittent.

`dmtp` serving additionally needs a combined sidecar file that no repository
publishes for this model (the one candidate is rejected with `invalid DFlash2 target
layer index`); offline `bench` accepts separate MTP and DFlash2 files. Verdict: the
fork's only win — plain single-stream decode — is exactly what the HTTP path cannot
deliver to more than one session.

## Related

- [Gufo Inference Engine](strix-halo-gufo-engine.md) — the container contract and pin discipline
- [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) — the same architecture at flagship size
- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md) — when drafting pays
- [Advanced Quantization and KV-Cache Methods](strix-halo-advanced-quant-methods.md) — what Q4/Q6/UD quants trade
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — why the sessions × context budget exists
