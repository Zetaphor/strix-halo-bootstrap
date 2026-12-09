---
type: Entity
title: The Reference Inference Stack (llama-swap, LiteLLM, toolboxes)
description: The target software stack for running multiple local models on one Strix Halo machine — llama.cpp in kyuz0 toolboxes, managed by llama-swap, fronted by LiteLLM.
tags: [llama-swap, litellm, inference-stack, strix-halo]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:20:00Z }
created: 2026-12-08
---

# The Reference Inference Stack

The setup this package documents is a three-layer stack. Each layer has one job, and each is replaceable, but together they let one 128 GB machine serve many models through one OpenAI-compatible endpoint.

```
client apps
    |
LiteLLM (Docker, port 4000)      <- gateway: named routes, keys, cost tracking
    |
llama-swap (port 10080)          <- model manager: loads/unloads llama-server on demand
    |
llama-server (in kyuz0 toolbox containers, or bare host binaries)
    |
Radeon 8060S via Vulkan (RADV) or ROCm
```

## Layer 1 — llama.cpp, inside toolboxes

llama.cpp is the serving engine (`llama-server`, OpenAI-compatible). On Strix Halo it runs either:

- directly on the host (Vulkan build), or
- inside **kyuz0/amd-strix-halo-toolboxes** containers (`toolbox` / podman), which ship tested ROCm and Vulkan builds for gfx1151.

Containers keep multiple engine versions side by side without library conflicts, which matters because this platform's best speeds often come from community forks and newer ROCm builds. See [Fedora Setup](strix-halo-fedora-setup.md) for how toolboxes are created.

## Layer 2 — llama-swap

**llama-swap** (<https://github.com/Kludex/llama-swap>) reads one YAML file (`~/llama-swap/llama-swap.config.yaml`), and each model is one entry with a `llama-server` command line plus aliases. It exposes one OpenAI API on port 10080 and starts, stops, and swaps backends as requests arrive. Run it as a systemd user service:

```bash
systemctl --user restart llama-swap
curl -s http://localhost:10080/health
```

Two configuration ideas carry all the weight:

1. **Macros.** Repeated flags live in named macros. The reference set:
   - `llama_server_base` — which container or binary runs llama-server;
   - `common_gpu_flags` — `-fa on -ngl 999` plus the backend-appropriate batch sizes;
   - `common_nommap` — `--no-mmap` (with the n-gram exception below).
2. **Groups.** Models in one group coexist in memory; a singleton group swaps between its members. On the reference machine the large flagship model sits alone in a `swap: true` group because two copies of it loaded at once consumed all RAM and triggered an OOM kill (2026-09-07). Do not put a 90 GB-class model in a co-resident group with another copy of itself.

## Layer 3 — LiteLLM

**LiteLLM** runs in Docker on port 4000. It gives every model a stable route name (`local/<Model-Name>`), handles API keys, and logs token usage and cost. Two operational facts learned the hard way:

- With `store_model_in_db: true`, a plain `docker compose restart` does **not** reload new model entries from the YAML. Use a full `down` + `up -d` cycle.
- LiteLLM forwards engine errors with its own prefix. When you debug a 400/500, check the engine's own response too — see the tool-count limit story in [Gufo Engine](strix-halo-gufo-engine.md).

## Concurrency rule for multiple resident models

Measured 2026-03 on the reference machine (Qwen3.5-35B-A3B + a 27B + a 9B loaded together): models that sit loaded but idle cost nothing — each model runs at full speed when it is the only one generating. The penalty appears only when requests to **different models overlap**:

| Model | One at a time | Simultaneous with others | Loss |
| --- | --- | --- | --- |
| 35B-A3B MoE | 33.5 tok/s, 261 ms TTFT | 15.4 tok/s, 29 s TTFT | −54% speed, TTFT 111× worse |
| 9B | 15.1 tok/s | 8.7 tok/s | −42% |
| 27B dense | 5.4 tok/s | 3.7 tok/s, 45 s TTFT | −33% |

**Recommendation:** load several models, use one at a time. If occasional overlap is unavoidable, pair the small model with the large one — the 9B was the most resilient and barely hurt the other model's time-to-first-token.

## What this looks like in practice

- One endpoint for everything: `http://localhost:10080/v1/chat/completions` (llama-swap direct) or `http://localhost:4000/v1/chat/completions` (through LiteLLM).
- Adding a model is a config edit plus a restart, not a server redeploy. See [Add a New Model](strix-halo-add-new-model-runbook.md).
- The flagship model on the reference machine does **not** use llama.cpp — it runs on the gufo engine behind the same llama-swap entry. See [Gufo Engine](strix-halo-gufo-engine.md).

## Related

- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md) — the measured flag set for a new entry
- [Serving ASR as an OpenAI-Compatible Service](strix-halo-asr-service-runbook.md) — how models that are not GGUF join LiteLLM beside this stack
