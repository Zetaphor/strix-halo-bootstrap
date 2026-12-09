---
type: Entity
title: Qwen3.8-Flash-Next on 128 GB Strix Halo
description: The flagship model of this setup — a 125B MoE with a 51B n-gram table that cannot fit in RAM the normal way, served by Gufo with a llama.cpp fallback route.
tags: [qwen, flash-next, moe, models, strix-halo]
generated: { by: dsh/0.2.1-rc.5, at: 2026-12-09T16:35:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Qwen3.8-Flash-Next on 128 GB Strix Halo

Qwen3.8-Flash-Next is the model this whole setup was tuned around: a **125B-parameter MoE with only 6B active per token**, a 51B n-gram embedding table, a 4B MTP head, native 262K context, and vision input. It is the "big model you can actually run" on a 128 GB Strix Halo, and it is also the model that produced most of the memory incidents documented in this package.

| Property | Value |
| --- | --- |
| Architecture | `qwen4exp` (Gated DeltaNet + Qwen Sparse Attention) |
| Parameters | 125B total + 51B n-gram table + 4B MTP head; 6B active per token |
| Context | 262K native, 1M with YaRN |
| Modalities | Text, image, video |
| License | Qwen Community License 1.0 |
| Model cards | <https://huggingface.co/Qwen/Qwen3.8-Flash-Next>, <https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF> |

## The architectural quirk that decides everything

The 51B n-gram table is a lookup table read sparsely — roughly 2.7 KB per generated token, about 3 MB/s of random reads. It belongs on SSD, not in RAM. Deployment therefore splits the model:

- **In fast memory (GPU):** the transformer weights, roughly 55–95 GB depending on quant.
- **On SSD (mmap):** the n-gram table shard, roughly 38 GB, paged in on demand.

Two direct consequences:

1. This model **breaks the `--no-mmap` rule** that every other Strix Halo model follows (see the [flag playbook](strix-halo-llama-cpp-flag-playbook.md)), and it **requires `-fit off`** because llama.cpp's auto-fit mis-sizes the `qwen4exp` architecture.
2. Its sparse attention (QSA) caps KV-cache growth — going from 32K to 131K context costs only about 3 GiB. Very large context is unusually cheap on this model.

## Quant choice

| Build | Size | Verdict on 128 GB |
| --- | --- | --- |
| Unsloth / huihui-ai **UD-Q4_K_XL** (4 shards, ~111 GB) | ~79 GB GPU + table pages | Works; the production quant since 2026-09-25 (with abliterated weights, below). |
| AtomicChat **AD-4.27bpw-Q4_K_M-M64** | 54.5 GB in fast memory + 38.4 GB table on SSD, 92.9 GB total | The most RAM-friendly layout; isolates the n-gram table into its own shard. Not loadable by gufo. |
| Unsloth UD-Q4_K_XL full-pin attempts | ~79 GB + pages | Leaves only 1–2 GB free at 8K context on this machine and crashes at 32K when the table is not handled with mmap. |

The reference machine serves the **huihui-ai abliterated** UD-Q4_K_XL build (<https://huggingface.co/huihui-ai/Huihui-Qwen3.8-Flash-Next-abliterated-GGUF>, refusal-behavior weight surgery) since 2026-09-25. Note that abliteration has no published KLD/quality data; re-evaluate output quality yourself.

## Production route: Gufo (default since 2026-09-25)

The engine, container flags, and API quirks are documented on the [Gufo Engine page](strix-halo-gufo-engine.md). Configuration summary (2026-12-01 state):

- Image `gufo-runtime:0.41.0` (the pin moved from `0.38.1` on 2026-12-08, same-day checks green), weights UD-Q4_K_XL + unsloth shared-Q8_0 MTP draft + unsloth `mmproj-BF16.gguf` (gufo rejects third-party mmproj re-exports).
- `--sessions 2 --context 262144`, adaptive MTP, `--reasoning-effort medium`.
- Memory envelope: ~95 GiB pinned, ~16.7 GiB host available at load. This configuration **requires** the disk-swapfile layout described in [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).
- Performance (measured 2026-12-01 at the current pin): **~60 tok/s warm decode averaged over 8k–70k prompt depth**, cold prefill at 55k ~16 s, cold model load ~29 s. With one session instead of two, aggregate decode pins at ~32 tok/s.

## Fallback route: llama.cpp (Nathanw fork, Vulkan)

If you want a llama.cpp path — or want to serve this model without podman — the tuned community fork **Nathanw1014/strix-halo-llamacpp** is the measured-best option. As of December 2026 the project lives at <https://github.com/halo-box/strix-llama.cpp>; the reference machine still runs the pre-migration v0.7.6.1 portable binary, and the flags below are **mandatory**, per upstream docs:

```
--load-mode mmap --no-host --no-repack --tensor-read-lazy on
-ot per_layer_token_embd.weight=CPU --n-cpu-moe 0 --parallel 1
```

Without `--load-mode mmap`, the Vulkan loader disables mmap because a GPU device is present, duplicates the ~26–95 GiB table into anonymous RAM, and the machine OOMs on real agent workloads (observed 2026-09-04). With the flags, process RSS stays in the low single-digit GiB.

Production llama.cpp flag set (2026-09-07 onward): `-fa on -ngl 999 -b 8192 -ub 2048 -t 4 -fit off`, q8_0 KV cache, `--cache-reuse 1`, MTP + ngram-mod speculation at `--spec-draft-n-max 6 --spec-draft-p-min 0.75`, a fixed community chat template (froggeric), `--reasoning-format deepseek`, `--reasoning-budget 8192`.

Performance on this route: cold prefill ~450 tok/s (13k+ prompts, llama-swap journal 2026-09), warm decode ~47 tok/s at 55k in a cached-prompt harness, and **~26–31 tok/s on real agent traffic at 50k+ prompt depth** (LiteLLM logs, 2026-09). Use the LiteLLM numbers, not harness headlines, for planning.

A second, ROCm-based llama.cpp fork (**EngramHalo.cpp**, <https://github.com/Aristo94/EngramHalo.cpp>) is kept as the stable fallback profile; it ran for days unattended before the gufo switch.

## Sampling

From the official model card:

- **Thinking mode:** `temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0`
- **Non-thinking mode:** `temperature 0.7, top_p 0.80, top_k 20, min_p 0.0, presence_penalty 1.5, repetition_penalty 1.0`

Two operational notes: the embedded GGUF chat template defaults reasoning effort to `xhigh` and rejects unknown effort values, so the reference setup uses the froggeric fixed template (llama.cpp) or `--reasoning-effort medium` (gufo); and a `--reasoning-budget` (8192) prevents long agent sessions from burning the whole output budget on thinking tokens and replying with empty content.

## Lessons attached to this model

- **Never run two copies of it at once.** Concurrent Flash-Next loads OOM-killed the host during a benchmark sweep (2026-09-07). Keep heavyweight models in a swap-style singleton group.
- **Cached-decode numbers can mislead.** A warm repeat of an identical 55k prompt measured 91 tok/s because 55k tokens of KV were reused; real traffic at the same depth runs ~26–31 tok/s. Benchmark with realistic prompt churn.
- **Engine choice here was made by measurement over months** (2026-09 through 2026-12): ROCm/HIP first (with a decode cliff that needed the hipCUB fix — decode fell from ~20 to ~5 tok/s past 1K context without it), then Nathanw Vulkan (+105% decode on upgrade 2026-09-09, +28% prefill 2026-09-16), then gufo as default with 2–3.7× prefill and steady decode. Every intermediate fork that promised more was benched and rejected.

## Related

- [Gufo Inference Engine](strix-halo-gufo-engine.md)
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md)
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md)
