---
type: Entity
title: Colibri GLM-5.2 on Strix Halo
description: A ~384 GB expert-streamed model that does not fit in RAM at all — it reads experts from SSD and generates at roughly 0.4 tokens per second.
tags: [colibri, glm, models, strix-halo, disk-streaming]
generated: { by: dsh/qwen3.8-flash-next, at: 2026-12-09T02:20:00Z }
stale_after: 2027-03-08
created: 2026-12-08
---

# Colibri GLM-5.2 on Strix Halo

Colibri GLM-5.2 answers a different question than the other models in this package: **how big a model can you run when it does not fit in RAM at all?** The int4 build occupies **~384 GB on disk** — three times the machine's memory — and the [JustVugg/colibri](https://github.com/JustVugg/colibri) runtime streams expert weights from SSD during generation.

This is the most experimental entry here, tested 2026-07-16/17. Treat it as a capability demo with practical-but-slow results, not a daily driver.

## Setup that worked

- Build: `./setup.sh` in the repo; sanity check with `make test-c`.
- Model: `mateogrgic/GLM-5.2-colibri-int4-with-int8-mtp` (<https://huggingface.co/mateogrgic/GLM-5.2-colibri-int4-with-int8-mtp>), on NVMe.
- Validation: `./coli doctor --ram 100 --json` passed. Its CUDA warning is expected — the binary ran CPU/AMD-only while an NVIDIA GPU was present on the test host.
- Disk reality check: measured throughput against a real model shard was **2.9–3.0 GB/s** (buffered and O_DIRECT). That number is the ceiling for cold expert reads.

## Results (2026-07-16, 24-token decode)

| Config | Cold tok/s | Warm tok/s | Warm prefill |
| --- | ---: | ---: | ---: |
| `TOPP=0.0`, MTP draft 3 | 0.28 | 0.28 | 48.8 s |
| `TOPP=0.0`, no draft | 0.31 | 0.30 | 47.6 s |
| `TOPP=0.7`, MTP draft 3 | 0.29 | 0.29 | 50.0 s |
| **`TOPP=0.7`, no draft** | **0.40** | **0.42** | 34.1 s |

Findings:

- **Best configuration: top-p 0.7 with MTP disabled** — about 0.42 tok/s warm. Sampling at 0.7 reduces expert reads per token while keeping output coherent.
- **MTP hurt here.** The draft head increased expert traffic and lowered throughput. Speculative decoding is not automatically a win when the bottleneck is disk streaming.
- Warm RSS reached ~86–89 GB: even a disk-streamed model wants most of your RAM for caching.

## Recommended default

```bash
COLI_MODEL=/path/to/GLM-5.2-colibri-int4-with-int8-mtp \
RAM_GB=100 TOPP=0.7 DRAFT=0 ./coli chat --ram 100 --temp 0
```

## Expectations and warnings

> [!WARNING]
> Budget your time with this model. Prefill on a one-paragraph prompt took 34–59 seconds, and a 24-token answer took about a minute. Long generations are coffee-break-to-lunch-break affairs. Also budget disk: 384 GB is more than one typical NVMe drive.

## Related

- [Strix Halo Hardware and Unified Memory](strix-halo-hardware-and-unified-memory.md) — why bandwidth and disk decide these speeds
- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md) — when MTP helps and when it does not
