---
type: Entity
title: Tencent Hy3 (Hunyuan 1M) on Strix Halo
description: A ~100 GB IQ2_M MoE that fills the machine and runs at ~10 tok/s baseline; its MTP mode could not be made to fit.
tags: [hunyuan, hy3, models, strix-halo, benchmarking]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Tencent Hy3 (Hunyuan 1M) on Strix Halo

Hy3 is the "what happens if I just fill the machine" model: the `satgeze/Hy3-1M-GGUF` **IQ2_M quant is ~94–100 GB**, sized for 128 GB-class hardware, with a 1M-token lineage. The LocalLLaMA claim that it runs on a 128 GB Strix Halo checked out on the reference machine — but its advertised MTP speedup did not.

Source files: <https://huggingface.co/satgeze/Hy3-1M-GGUF> (and `vcruz305/Hy3-GGUF`).

## Bring-up requirements (measured 2026-07-17)

- **Recent llama.cpp is mandatory.** The architecture (`hy_v3`) landed in mainline via llama.cpp PR #25395; the ROCm toolbox binary of that week failed with `unknown model architecture: hy_v3`. Build or download a current llama.cpp rather than trusting a container of the same week.
- **`--jinja` is required**, plus the repo's `chat_template_llamacpp.jinja` file, for correct chat behavior.
- A validated baseline server start (host Vulkan build b10065):

```bash
llama-server --host 127.0.0.1 --port 18081 \
  -m hy3-1M-MTP-IQ2_M.gguf \
  -fa on --no-mmap \
  --ctx-size 32768 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --parallel 1 --jinja \
  --chat-template-file chat_template_llamacpp.jinja
```

## Results (2026-07-17 — the oldest benchmark in this package)

**Baseline runs.** Stable measured generation: **10.2–10.5 tok/s** at 32K context, `temperature 0`, 256-token completions.

**MTP does not fit.** `--spec-type draft-mtp` failed to load in every attempt — a Vulkan out-of-memory during MTP context allocation (`ErrorOutOfDeviceMemory`). The sweep covered context 32768/8192/4096/2048, KV at q8_0 and q4_0, batches down to 32, draft depth 1, and GPU-layer limits from 500 to 200. Nothing both loaded and served. The conclusion at the time: with a ~100 GB model on a 128 GB machine, there is no headroom left for the MTP machinery.

Recommendation: **run Hy3 baseline.** Keep the MTP entry as an experiment to re-test after engine improvements, not as the default.

## Quant options

| Quant | Size | Use |
| --- | --- | --- |
| `hy3-1M-MTP-IQ2_M.gguf` | ~100 GB | Quality-first; the tested file. |
| `hy3-1M-IQ1_M.gguf` | ~62 GB | Lower-risk fit and smoke tests; lower quality ceiling. |

Keep only one Hy3 quant on disk at first — at these sizes, storage and RAM both matter.

## Troubleshooting quick list

- `unknown architecture`: your llama.cpp predates `hy_v3`; update.
- Garbled chat: add `--jinja` and pass the repo's chat-template file.
- MTP will not load: this is expected on 128 GB with IQ2_M; see above.
- Out of memory generally: reduce `--ctx-size` and unload other large models — see [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md).

## Related

- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md)
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
