---
type: Runbook
title: Adding a New Local Model
description: The end-to-end procedure for bringing a new GGUF model onto this stack — download, llama-swap entry, groups, LiteLLM route, restart, and validation.
tags: [runbook, llama-swap, litellm, models]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
created: 2026-12-08
---

# Adding a New Local Model

This is the procedure the reference machine uses every time a new model joins the stack. It assumes the layers from [The Reference Inference Stack](strix-halo-inference-stack.md) exist: llama-swap on port 10080 with config `~/llama-swap/llama-swap.config.yaml`, and LiteLLM in Docker on port 4000 with `~/docker/litellm/litellm_config.yaml`.

Before starting, gather: the Hugging Face repo and exact GGUF filename; the model's context size and recommended sampling parameters; whether it needs `--jinja`; whether it has an `mmproj` vision file; and the active parameter count if it is an MoE. **Unsloth GGUF repo pages reproduce the model card with all of these answers — check there first.**

## 1. Download

```bash
hf download <HF_REPO> <GGUF_FILE.gguf> --local-dir ~/Models
```

Vision models, both pieces at once:

```bash
hf download <HF_REPO> --include "*Q8_K_XL*" --include "*mmproj*" --local-dir ~/Models
```

Multi-shard models (several `.gguf` parts) need their own subdirectory: `mkdir ~/Models/<name>` and point `--local-dir` at it.

> [!WARNING]
> Some repos save the vision file with a generic name like `mmproj-F16.gguf`. Rename it to a model-prefixed name (e.g. `Qwen3.6-27B-mmproj-F16.gguf`) or a later download of a second model will overwrite it silently.

## 2. Add the llama-swap entry

Add a key under `models:` in `llama-swap.config.yaml`. A standard chat model:

```yaml
"my-model":
  cmd: >
    ${llama_server_base}
    -m ${models_dir}/My-Model.gguf
    ${common_gpu_flags} ${common_nommap}
    --ctx-size 32768
    --cache-type-k q8_0 --cache-type-v q8_0
    --jinja
    --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0.0 --presence-penalty 1.5
  aliases:
    - "openai/my-model"
    - "local/My-Model"
```

Omit lines that do not apply: no `--jinja` if the model does not need it, no `--mmproj` for text-only models. Check the [flag playbook](strix-halo-llama-cpp-flag-playbook.md) for what the macros expand to and for the n-gram-table exception: **models with large on-disk embedding tables must omit `${common_nommap}` and add `-fit off`**.

## 3. Choose the group

Small and mid-size models join the co-resident group (all loadable together, no swapping). A model above roughly 60–70 GB belongs in the **swap-style singleton group** (`swap: true`): only one heavyweight model loads at a time, and loading two of them concurrently risks consuming the whole RAM budget — see [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).

## 4. Add the LiteLLM route

```yaml
- model_name: local/My-Model
  litellm_params:
    model: openai/my-model
    api_base: http://host.docker.internal:10080/v1
    api_key: "dummy"
```

The `model:` value must match one of the llama-swap aliases (the `openai/...` form) or LiteLLM reports "no healthy deployments".

## 5. Restart both layers

```bash
systemctl --user restart llama-swap
cd ~/docker/litellm && docker compose down litellm && docker compose up -d litellm
```

The full LiteLLM down/up cycle matters: with `store_model_in_db: true`, a plain `restart` does not reload new YAML entries.

## 6. Validate

```bash
# engine manager, direct:
curl -s http://localhost:10080/v1/chat/completions -H "Content-Type: application/json" \
  -d '{"model":"my-model","messages":[{"role":"user","content":"Say hello"}],"max_tokens":32}' | python3 -m json.tool

# gateway:
curl -s http://localhost:4000/v1/chat/completions -H "Content-Type: application/json" \
  -H "Authorization: Bearer <key>" \
  -d '{"model":"local/My-Model","messages":[{"role":"user","content":"Say hello"}],"max_tokens":32}' | python3 -m json.tool
```

The first request through llama-swap triggers the model load; a 90 GB file can take a minute or two, so raise any client timeouts during validation.

## 7. Optional: preload

To avoid the cold load on first request, add the model key to `hooks.on_startup.preload` in `llama-swap.config.yaml`. For benchmarking, do the opposite: turn preload off so the test harness decides which backend loads when.

## Troubleshooting quick table

| Symptom | Likely cause |
| --- | --- |
| llama-swap will not start | YAML indentation or a duplicate key; check `journalctl --user -u llama-swap`. |
| "no healthy deployments" from LiteLLM | New entry not loaded (needs full down/up), or `model:` does not match a llama-swap alias. |
| Garbled output | Missing `--jinja`, or the model is sensitive to KV quantization — try `--cache-type-k bf16 --cache-type-v bf16`. |
| Absurdly slow generation | The GPU is not actually being used — missing `amdgpu` module after a kernel update; see [Fedora Setup](strix-halo-fedora-setup.md). |
| Out of memory at load | Another large model is resident; move the new one to the singleton group or lower `--ctx-size`. |
| Slow first response only | Model not preloaded; the load happened on the first request. |
