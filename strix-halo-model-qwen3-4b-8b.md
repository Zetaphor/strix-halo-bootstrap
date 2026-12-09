---
type: Entity
title: Qwen3-4B and Qwen3-8B on Strix Halo
description: The small utility models of the setup — fast chat and rewrite routes, the defaults the reference machine uses for Qwen chat, and a note on local fine-tuning.
tags: [qwen, models, strix-halo, fine-tuning]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T03:10:00Z }
created: 2026-12-08
---

# Qwen3-4B and Qwen3-8B on Strix Halo

The 4B and 8B Qwen3 models are the utility players: they load in seconds, cost almost no memory (4–7 GB), and handle the fast jobs — rewrites, classification, simple chat, persona replies — while the big models handle the hard ones.

## Serving defaults that worked

Qwen instruct chat entries on the reference machine used:

```
--jinja --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0.0 --presence-penalty 1.5 --repeat-penalty 1.0
```

A general rule that saved time on every model in this package: **Unsloth GGUF repos reproduce the original model card**, including recommended sampling parameters, context length, and whether `--jinja` is needed. Check the GGUF repo page first instead of hunting for the base model's card.

## What to expect on this hardware

- A 9B-class model measured **15.1 tok/s** generation, non-thinking, running solo on the iGPU through llama.cpp/Vulkan (2026-03 benchmark; quantization not recorded). Smaller quants and smaller models scale up roughly with bytes-per-token against the ~218 GB/s memory ceiling.
- In the same benchmark series, the small model was the **most contention-resilient** of the fleet: it lost the least speed when other models ran requests at the same time, and barely affected the larger models' time-to-first-token. Pair a small model with a large one when you need occasional concurrency.
- Memory-wise these models are nearly free: several can sit loaded next to a big model without touching the budget in [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).

## Fine-tuning note (2026-07 / 2026-09)

These two models were also the bases for local persona fine-tunes on the reference machine, which proved the training story as well as the inference story:

- **Qwen3-4B** was QLoRA fine-tuned **on the Strix Halo itself** (2026-07) and exported to GGUF (`Q8_0`) for serving. 4B was the easiest model to steer with a small dataset.
- **Qwen3-8B** (v3) fine-tuned later, exported to `Q6_K` (~6.3 GB GGUF). A persona served from that quant was comfortably interactive on the reference machine.
- The pipeline that worked end to end: dataset → QLoRA → merge → GGUF export (`llama.cpp quantize`, Q6_K/Q8_0) → llama-swap entry. Full training frameworks (Unsloth on ROCm via pip-packaged TheRock) run on this hardware, so if your friend wants to fine-tune, the platform supports it without any extra box.

## Related

- [The Reference Inference Stack](strix-halo-inference-stack.md) — how these join the multi-model setup
- [Lemonade NPU](strix-halo-lemonade-npu.md) — an 8B-class Qwen is also the NPU's sweet spot
