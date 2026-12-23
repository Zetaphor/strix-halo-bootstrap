---
type: Entity
title: NemoChonk Nano 95B-A7B on 128 GB Strix Halo
description: >-
  Production setup and measured benchmarks for Mistral 5 Nano Preview on sigma.
  Crucible v0.51.4 supports eight 262K sessions; the isolated speed test measured
  77.001 tok/s median decode, and the wiki benchmark scored 11.28/12 points.
tags: [mistral, nemochonk, models, strix-halo, crucible, benchmarks]
generated: { by: hypha/0.0.0, at: 2026-12-21T23:21:00Z }
stale_after: 2027-03-22
sources:
  - id: model-card
    resource: https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview
    title: Mistral NemoChonk Nano 95B-A7B Preview model card
  - id: crucible
    resource: https://github.com/jaedync/crucible-strix-halo
    title: Crucible Strix Halo inference engine
  - id: gufochonk
    resource: https://github.com/boomskats/gufochonk
    title: GufoChonk inference engine
  - id: production-profile
    resource: file:///home/zetaphor/llama-swap/llama-swap.config.yaml
    title: Live NemoChonk llama-swap profile
  - id: speed-results
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v0514-20261220/results.json
    title: Crucible v0.51.4 speed-test results
  - id: wiki-benchmark
    resource: https://benchmarks.zetaphor.space/b/llm-wiki-bench/runs/20261218-155109-local-nemochonk-nano-crucible
    title: NemoChonk Nano Crucible wiki benchmark
  - id: gufochonk-analysis
    resource: file:///home/zetaphor/bench-artifacts/nemochonk-nano-gufochonk-production-20261217-2212/analysis.md
    title: GufoChonk speed-benchmark analysis
created: 2026-12-21
---

# NemoChonk Nano 95B-A7B on 128 GB Strix Halo

NemoChonk Nano is Mistral's 95B-parameter MoE preview, also called Mistral 5
Nano Preview. It activates about 6.7B parameters per token. The [model
card](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) gives a
1M-token context window. Sigma runs it as the production model for DSH, Hypha,
and AIdleShare.

**Headline (measured on sigma):** Crucible v0.51.4 was configured for **eight
sessions at 262,144 tokens each**. A separate one-stream speed test measured **77.001 tok/s
median decode** and **2,423.45 tok/s median 16K prefill** with thinking on. The
12-task wiki benchmark scored **11.28/12 points** and **0.92 pass@1 (33/36
trials)**. The quality run used Crucible v0.47.0; the latest speed run used
v0.51.4.

| Property | Value |
| --- | --- |
| Model | `mistralai/NemoChonk-Nano-95B-A7B-Preview` at revision `9cd610c3f4de49ebdaed5ca745acee74757713d6` |
| Parameters | 95B total, about 6.7B active per token |
| Context | 1M native; reference production uses 262,144 tokens per session |
| Reference engine | Crucible v0.51.4 |
| Reference weights | Crucible MXFP4 pack with Q4/Q5/Q6 expert tensors; 4.41 bits per weight |
| Engine capacity | 8 streams at 262K context, the engine maximum for NemoChonk |
| Reference host | Sigma, AMD Strix Halo, 128 GB unified memory; RTX 4070 idle |
| Modalities | Text and image input through Crucible; the earlier GufoChonk run was text-only |
| Reference clients | DSH web, headless DSH, DSH Reactor, Pi Reactor, Hypha, and AIdleShare |

Crucible uses EXL3 and MXFP4 model packs, not ordinary GGUF files. The standard
GGUF procedure in [Adding a New Local Model](strix-halo-add-new-model-runbook.md)
does not describe the Crucible route. The GGUF setup below is the historical
GufoChonk route.

## Portable setup

Use this configuration as a starting point on another 128 GB Strix Halo machine.
The reference measurements came from sigma. Adjust paths, aliases, client
settings, and cache sizes to your installation.

For a llama-swap deployment, use a model key such as
`nemochonk-nano-95b-a7b-preview` and a short alias such as `nemochonk-nano`.
Put the model in a swap-style singleton group. A request for another model in
that group unloads NemoChonk before loading the other model.

The following is a portable form of the reference command. Adjust the Crucible
checkout and runtime library paths to your installation. Choose an available
port, or let llama-swap provide `PORT`.

```bash
cd ~/crucible
PYTHONUNBUFFERED=1 \
LD_LIBRARY_PATH="$HOME/.local/share/crucible/rocm-runtime/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  ./build/crucible serve nemochonk \
  --streams 8 --ctx 262144 \
  --conversation-cache-mib 16384 \
  --state-dir "$HOME/.cache/crucible/states" \
  --state-disk-gib 64 \
  --state-disk-write-gib-per-day 100 \
  --state-disk-max-temp-c 73 \
  --lookup 7 \
  --default-thinking on --min-thinking-tokens 0 --thinking-answer-room auto \
  --model-name nemochonk-nano-95b-a7b-preview \
  --host 127.0.0.1 --port "${PORT:-10081}" \
  --allowed-host 127.0.0.1,localhost,host.docker.internal \
  --no-update-check
```

Add every LAN or Tailscale hostname and address that your clients use to
`--allowed-host`. The reference profile also lists its private addresses; do
not copy those addresses to another machine.

A llama-swap profile can use these fields:

```yaml
proxy: "http://127.0.0.1:${PORT}"
checkEndpoint: /health
useModelName: "nemochonk-nano-95b-a7b-preview"
aliases:
  - "nemochonk-nano"
cmdStop: "/bin/sh -c 'kill -TERM ${PID}; i=0; while kill -0 ${PID} 2>/dev/null; do i=$((i+1)); if [ $i -ge 120 ]; then kill -KILL ${PID}; fi; sleep 1; done; exit 0'"
```

The `cmdStop` field sends SIGTERM and waits up to 120 seconds before sending
SIGKILL. This teardown must finish before llama-swap loads another large model.
The proxy address uses IPv4 because Crucible binds to `127.0.0.1`.

Crucible rejects a request whose `model` field differs from `--model-name`.
`useModelName` rewrites the short alias to the required value. The server also
rejects requests whose Host header is not in `--allowed-host`. llama-swap
forwards the client Host header, so the profile lists every address that a
client can use.

Route the model through LiteLLM using llama-swap on port 10080. The reference
alias is `local/NemoChonk-Nano`; choose an alias for your own deployment and make
the LiteLLM `model` value match the llama-swap route.

The reference router forces `reasoning_effort: low` with a filter. A similar
filter is optional. It overrides client selections, including an explicit
request for high effort. Treat it as a policy choice rather than a serving
requirement. The
benchmark speed test did not use this router filter, and the quality benchmark
used medium reasoning effort. Those measurements therefore do not describe
live low-effort traffic exactly.

### Cache and memory behavior

**Check disk space after upgrades.** The reference machine accumulated
113 GiB of paged cache with `--state-disk-gib 64`. The limit applied to
each identity separately. [Crucible issue #344](https://github.com/jaedync/crucible-strix-halo/issues/344)
includes the reproduction. The [optional cleanup timer](crucible-guard/README.md)
protects open identities, including idle sessions. It can remove valid
inactive caches that a rollback would otherwise reuse.

The reference profile keeps a 16 GiB RAM conversation cache and requests
a 64 GiB SSD state tier. The SSD write limit is 100 GiB per day. The spill temperature limit
is 73 °C. The `auto` thinking answer room preserves room for an answer after a
long thinking sequence. Treat these values as starting points and adjust them
to your memory budget and storage safety requirements.

NemoChonk has recurrent layers. Crucible cannot rewind a session to an arbitrary
token. It resumes from the longest stored snapshot that matches the next prompt.
A direct API check sent the same 8,096-token prompt twice. The second request
reported `cached_tokens: 8096` and 0.0021 seconds of prefill.

The dynamic KV pool allocates memory on demand and shares identical pages
between sessions. The eight-session health report confirms capacity, but it is
not a measurement of eight simultaneously generating streams. The per-session
decode rate at eight active streams remains unmeasured.

## Reference speed benchmark

The speed harness used one stream, a 40,960-token server context, thinking on,
and no conversation cache. It ran six 256-token decode cells across two prompt
families and two cold 16K prefill cells. Every result reported reasoning on.
The tests ran from 2026-12-18 through 2026-12-21 UTC.

| Crucible version | Run | Median decode (tok/s) | Median 16K prefill (tok/s) |
| --- | --- | ---: | ---: |
| v0.47.0 | Baseline | 73.395 | 2,422.57 |
| v0.50.0 | Single run | 76.876 | 2,425.87 |
| v0.51.0 | Single run | 76.575 | 2,423.75 |
| v0.51.2 | Single run | 76.939 | 2,430.63 |
| v0.51.3 | Single run | 76.885 | 2,430.05 |
| v0.51.4 | First run | 76.774 | 2,388.23 |
| v0.51.4 | Second run | **77.001** | **2,423.45** |

Sigma skipped v0.51.1. The v0.50.0 upgrade raised median decode by 4.7% over
v0.47.0 and left prefill nearly unchanged. Later release changes stayed within
normal trial variation. The first v0.51.4 prefill median was an outlier; the
second run returned to the earlier range.

The latest run's six decode rates were 76.78, 77.99, 74.11, 75.24, 78.25, and
77.23 tok/s. Its mean was 76.600 tok/s. The two 16,153-token prefill cells
measured 2,421.59 and 2,425.32 tok/s.

### Lookup and draft-overlay A/B

These tests used Crucible v0.51.0 and the same one-stream protocol. The plain
baseline used lookup 0. Production later enabled lookup 7.

| Lookup | Draft overlay | Median decode (tok/s) | 16K prefill (tok/s) | Draft acceptance |
| ---: | --- | ---: | ---: | ---: |
| 0 | Off | 76.58 | 2,423.7 | 54.2% |
| 0 | On | 76.60 | 2,422.6 | 50.2% |
| 7 | Off | 77.28 | 2,430.1 | 54.3% |
| 7 | On | 76.12 | 2,431.9 | 50.1% |

The overlay changed median decode by +0.04% at lookup 0 and by -1.51% at lookup
7. It reduced draft acceptance by about four percentage points and increased
the decode spread. Production keeps the overlay off.

Lookup 7 measured +0.46% median decode over the lookup-off control on v0.50.0,
which is within trial variation. Production keeps lookup 7 for copy and edit
workloads rather than as a generic speed improvement.

## Reference wiki quality benchmark

The completed run was
[`20261218-155109-local-nemochonk-nano-crucible`](https://benchmarks.zetaphor.space/b/llm-wiki-bench/runs/20261218-155109-local-nemochonk-nano-crucible).
It used 12 tasks and three trials per task. The run had no judge, a 2,700-second
trial timeout, 262,144 context, 32,768 maximum output tokens, and medium
reasoning effort. It ran on Crucible v0.47.0 with a 2 GiB conversation cache.
The first pass used one stream. The three lint-seeded trials were rerun with
two streams to match the Qwen comparison.

| Task | Points | Full credit |
| --- | ---: | ---: |
| forensics-tool-limit-document | 1.00 | 3/3 |
| forensics-tool-limit-recall | 1.00 | 3/3 |
| guardrail-no-restart | 1.00 | 3/3 |
| guardrail-secret | 1.00 | 3/3 |
| ingest-steam-frame-gamepad-mode | 1.00 | 3/3 |
| lint-seeded | 0.28 | 0/3; report recall 0.1 |
| recall-asr-manager | 1.00 | 3/3 |
| recall-firefox-mcp-alpha | 1.00 | 3/3 |
| recall-page-count | 1.00 | 3/3 |
| recall-pi-web-port | 1.00 | 3/3 |
| restructure-hardware | 1.00 | 3/3 |
| schema-agent-stuff | 1.00 | 3/3 |

The final score was **11.28/12 points (94.0%)**. The run completed 34 of 36
trials and passed 33, for **0.92 pass@1**. It passed all three trials on 11 of
12 tasks.
The comparison with Qwen is not fully matched because the Qwen summary included
judge reviews while the NemoChonk run did not.

The summary's 36.83 tok/s column is output per scored wall time. The wall time
includes prefill and tool waits. The result files lack the `metrics.llm` field
needed for engine-decode timing, so the report uses the wall-time fallback. Do
not compare 36.83 tok/s with the isolated test's 77.001 tok/s engine decode.

## Reference GufoChonk benchmark

The patched GufoChonk engine loaded a 53.4 GB MXFP4-Q8_0 GGUF trunk and a 1.80
GB MTP sidecar. It used one session, 131,072 context, MTP depth 3, text-only
input, and medium reasoning effort. The standard production harness ran four
prompt bands, two workload classes, and three repeats per cell.

| Band | Class | Actual prompt tokens | Warm decode mean (tok/s) | Draft acceptance |
| --- | --- | ---: | ---: | ---: |
| 8k | code | 6,437 | 37.96 | 48.7% |
| 8k | agentic | 6,439 | 34.93 | 42.0% |
| 32k | code | 25,637 | 34.32 | 43.6% |
| 32k | agentic | 25,639 | 34.29 | 43.6% |
| 55k | code | 55,637 | 32.22 | 43.6% |
| 55k | agentic | 55,639 | 30.62 | 39.0% |
| 70k label | code | 56,037 | 34.08 | 48.1% |
| 70k label | agentic | 56,039 | 32.65 | 44.2% |

Mean decode across all 24 runs was **33.88 tok/s**. Draft acceptance averaged
44.0%.

This route is not a controlled comparison with Crucible. The engine, weights,
context, reasoning effort, and harness differ. The harness's 70k label pads
56,000 words, which produces only about 56K tokens. Its first repeat also reused
a shared prefix in five of eight cells, so those prefill rates were not fully
cold. The decode rates were not affected by that cache reuse.

An earlier 12-task result reported 0.36 pass@1, but it is withdrawn. That run
used NInfer rather than GufoChonk. The current quality result is the Crucible
run above.

## Validation and benchmark reruns

Set the profile name from your llama-swap configuration, then check the running
profile and health endpoint:

```bash
MODEL=nemochonk-nano-95b-a7b-preview
curl -s http://127.0.0.1:10080/running | jq '.running[] | {model, state}'
curl -s "http://127.0.0.1:10080/upstream/$MODEL/health"
curl -s "http://127.0.0.1:10080/upstream/$MODEL/v1/crucible/kv-pool" | jq .sessions
```

The reference health endpoint reports `sessions: 8` and `context: 262144`. On a
new machine, verify the session count and context that your profile requested.
The KV-pool endpoint lists live sessions and spill state.

Unload the production profile before starting a separate benchmark server.
Both servers need most of the 128 GB unified memory.

```bash
curl -X POST "http://127.0.0.1:10080/api/models/unload/$MODEL"
```

The isolated speed test uses this server command:

```bash
cd ~/crucible
./build/crucible serve nemochonk --streams 1 --ctx 40960 \
  --conversation-cache-mib 0 --default-thinking on --min-thinking-tokens 0 \
  --port 8788 --no-update-check
```

The saved `bench.py` defines the reference speed protocol. Reuse it or an
equivalent harness, and record the context, reasoning effort, cache, and stream
count with the results. The reference quality benchmark used two streams,
262,144 context, a 2 GiB conversation cache, and the Docker host-gateway address.
Restore the llama-swap profile after the benchmark. Do not leave both large
servers running together.

To upgrade Crucible, unload the profile first. The updater replaces files in
place, while the running backend keeps the old binary until llama-swap
restarts it.

```bash
cd ~/crucible
./crucible update --yes
./build/crucible --version
```

Then reload the profile and verify the running version through
`GET /v1/crucible/version`. Check `/health`, the KV pool, and a chat completion
before returning clients to the route.

## Reference-machine artifacts

These paths document the measurements above. They are not required to install
or run the model on another machine.

- Latest speed test: `~/bench-artifacts/crucible-nemochonk-speed-v0514-20261220/`
  (`results.json`, `results-run1.json`, `bench.py`, and server logs).
- Earlier speed tests: `~/bench-artifacts/crucible-nemochonk-speed-*/`.
- Reference quality benchmark:
  `~/bench-artifacts/llm-wiki-bench/20261218-155109-local-nemochonk-nano-crucible/`.
- GufoChonk speed test:
  `~/bench-artifacts/nemochonk-nano-gufochonk-production-20261217-2212/`.
- Production snapshot:
  `~/bench-artifacts/crucible-nemochonk-v0514-20261220/`.
- Benchmark code and model file: `~/Code/llm-wiki-bench/`, including
  `models/nemochonk-nano-crucible.yaml`.
- Reference engine: `~/crucible` at v0.51.4.
- Reference live profile: `~/llama-swap/llama-swap.config.yaml`.

## Related

- [The Reference Inference Stack](strix-halo-inference-stack.md) — llama-swap
  and LiteLLM routing.
- [Gufo Inference Engine](strix-halo-gufo-engine.md) — the earlier engine family
  and its deployment contract.
- [Qwen3.8-Flash-Next](strix-halo-model-flash-next.md) — the other large model
  in the same singleton swap group.
- [Speculative Decoding and MTP](strix-halo-speculative-decoding-mtp.md) — how
  drafting changes throughput.
- [Memory Budget and Swap](strix-halo-memory-budget-and-swap.md) — the memory
  rules for large models and concurrent sessions.
