---
type: Concept
title: Speculative Decoding and MTP on Strix Halo
description: When speculative decoding doubles speed on this hardware and when it loses — same-family drafts, MoE models, MTP heads, and the measured failure cases.
tags: [speculative-decoding, mtp, strix-halo, performance]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
created: 2026-12-08
---

# Speculative Decoding and MTP

Speculative decoding runs a small **draft** model to propose several tokens, then verifies them in one pass of the big **target** model. On Strix Halo it is the single biggest speed lever for dense models — up to about 2× with a classic draft, more with MTP — and a measured **loss** in several common situations. This page is the decision guide, built from benchmark runs dated 2026-04 through 2026-09.

MTP (Multi-Token Prediction) is the special case where the prediction heads ship **inside the model weights**, so no separate draft file is needed. MTP GGUFs carry extra tensors and are not interchangeable with standard GGUFs of the same model.

## The rules, in order of evidence strength

1. **The draft must be same-family.** Draft tokens only pay off if the target accepts them, and acceptance comes from shared architecture and training, not a shared vocabulary. A same-family draft doubled throughput; cross-generation drafts landed at −0.8–0.9% (measured 2026-04-26, Qwen3.5 drafts under Qwen3.6-27B, even a 0.8B one).
2. **Dense, slow models benefit; fast MoE models lose.** The 31B-class dense model went 6.17 → 12.31 tok/s (**+99.7%**) with a same-family draft, because at ~6 tok/s it is starving on memory bandwidth and verification batches the reads. The 4B-active MoE at 40.92 tok/s got **−27.2%** with the same trick: it was never bandwidth-starved, so the draft overhead was pure cost. Do not add speculation to an MoE already above roughly 15–20 tok/s.
3. **MTP needs memory headroom.** The Qwen3.8-27B MTP variant measured 9.59 → 18.01 tok/s decode (+88%, 2026-08-15), and the earlier Qwen3.6-27B MTP project reported up to ~4.8× on this hardware class (2026-05). But Tencent Hy3's MTP mode **could not be loaded at all** on a 128 GB machine with the ~100 GB IQ2_M quant — no context size, KV quant, or batch setting escaped out-of-memory (2026-07-17).
4. **MTP is not automatically a win for disk-streamed models.** Colibri GLM-5.2, which streams experts from SSD, ran *slower* with its MTP draft enabled (2026-07-16): the draft multiplies expert reads.
5. **Shallow drafts beat deep drafts here.** On Qwen3.8-27B, draft depth 2 beat depth 5 (18.01 vs 15.16 tok/s, 2026-08-15). Deeper speculation costs more verification than the acceptance rate repays on this bandwidth profile.
6. **Always benchmark before committing.** Every one of these results flipped somewhere across model families. Use the same prompt, `temperature 0`, and `max_tokens`, one variable at a time, three measured runs after one warmup.

## Configuration patterns (llama.cpp, 2026 syntax)

Classic draft model:

```
-md Draft.gguf -ngld 999 --draft-max 4 --draft-min 1 --parallel 1
```

MTP: `--spec-type draft-mtp --spec-draft-n-max 2` (the depth that measured best), with `--parallel 1`. Confidence gating, when a model needs it, is `--spec-draft-p-min` (Hy3's published recipe used 0.75). Production Flash-Next on llama.cpp used the combination `--spec-type draft-mtp,ngram-mod --spec-draft-n-max 6 --spec-draft-p-min 0.75`.

Two operational traps from the bring-up days: speculation entries must use `--parallel 1` (single slot), which in turn is incompatible with `--cache-ram`/`-ctxcp` context-checkpoint flags; and MTP plus a vision `--mmproj` crashed on the builds of 2026-05. Flag names also drifted through 2026 — check `llama-server --help` for the verbs your build knows.

## Where the current setup stands (2026-09/12)

- Flash-Next on gufo runs **adaptive MTP** (draft depth up to 7) with measured acceptance 60–77% on real traffic; the gufo engine treats it as a first-class path.
- The llama.cpp Flash-Next route runs MTP + ngram-mod at depth 6 as production default.
- Qwen3.8-27B production route is the MTP n2 variant.
- Muse Glimmer 30B: MTP unsupported at test time; Tencent Hy3: MTP unaffordable memory-wise; GLM-5.2 colibri: MTP counterproductive.

## Related

- [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) and [Qwen3.8-27B](strix-halo-model-qwen38-27b.md) — where speculation pays
- [Tencent Hy3](strix-halo-model-tencent-hy3.md) — where it does not fit
- [llama.cpp Flag Playbook](strix-halo-llama-cpp-flag-playbook.md)
