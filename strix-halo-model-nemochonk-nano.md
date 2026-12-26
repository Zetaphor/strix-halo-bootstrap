---
type: Entity
title: NemoChonk Nano 95B-A7B on 128 GB Strix Halo
description: >-
  Production setup and measured benchmarks for NemoChonk Nano on 128 GB Strix
  Halo. Crucible v0.59.0 supports eight 262K sessions; the isolated speed test
  with thinking pinned open measured 86.311 tok/s median decode and 3,262.487
  tok/s median 16K prefill, and the wiki benchmark scored 11.28/12 points.
tags: [mistral, nemochonk, models, strix-halo, crucible, benchmarks]
generated: { by: hypha/0.0.0, at: 2026-12-26T20:10:00Z }
stale_after: 2027-03-25
sources:
  - id: model-card
    resource: https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview
    title: Mistral NemoChonk Nano 95B-A7B Preview model card
  - id: crucible
    resource: https://github.com/jaedync/crucible-strix-halo
    title: Crucible Strix Halo inference engine
  - id: crucible-v0582
    resource: https://github.com/jaedync/crucible-strix-halo/releases/tag/v0.58.2
    title: Crucible v0.58.2 release notes
  - id: crucible-conversation-cache
    resource: https://github.com/jaedync/crucible-strix-halo/blob/v0.58.2/docs/CONVERSATION_CACHE.md
    title: Crucible conversation cache documentation
  - id: crucible-spill-source
    resource: https://github.com/jaedync/crucible-strix-halo/tree/v0.58.2/engine/runtime
    title: Crucible v0.58.2 state-disk source
  - id: gufochonk
    resource: https://github.com/boomskats/gufochonk
    title: GufoChonk inference engine
  - id: production-profile
    resource: file:///home/zetaphor/llama-swap/llama-swap.config.yaml
    title: Live NemoChonk llama-swap profile
  - id: speed-v0582
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v0582-20261225/results-pinned-guard-off-run1.json
    title: Crucible v0.58.2 speed-test run 1
  - id: speed-v0582-run2
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v0582-20261225/results-pinned-guard-off-run2.json
    title: Crucible v0.58.2 speed-test run 2
  - id: speed-v0582-run3
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v0582-20261225/results-pinned-guard-off-run3.json
    title: Crucible v0.58.2 speed-test run 3
  - id: speed-v057
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v057-20261224/results-pinned-guard-off.json
    title: Crucible v0.57.0 speed-test guard-off results
  - id: speed-v0514
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v0514-20261220/results.json
    title: Crucible v0.51.4 speed-test results
  - id: kv-pool-v0582
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-v0582-20261225/kv-pool-after-days-writes.json
    title: Crucible v0.58.2 KV-pool reading after a day of spill writes
  - id: wiki-benchmark
    resource: https://benchmarks.zetaphor.space/b/llm-wiki-bench/runs/20261218-155109-local-nemochonk-nano-crucible
    title: NemoChonk Nano Crucible wiki benchmark
  - id: gufochonk-analysis
    resource: file:///home/zetaphor/bench-artifacts/nemochonk-nano-gufochonk-production-20261217-2212/analysis.md
    title: GufoChonk speed-benchmark analysis
  - id: crucible-abliterated
    resource: https://github.com/jaedync/crucible-strix-halo/blob/main/docs/ABLITERATED.md
    title: Crucible abliterated mode documentation
  - id: nemochonk-uncensored
    resource: https://huggingface.co/OpenUncensored/NemoChonk-Nano-95B-A7B-Uncensored
    title: NemoChonk Nano abliteration sidecar repository
  - id: production-abliterated-log
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-abliterated-20261226/engine-log-stream.txt
    title: Engine log stream showing the NemoChonk ablation load line
  - id: crucible-v059
    resource: https://github.com/jaedync/crucible-strix-halo/releases/tag/v0.59.0
    title: Crucible v0.59.0 release notes
  - id: speed-v059
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v059-20261226/results-pinned-guard-off-run1.json
    title: Crucible v0.59.0 speed-test run 1
  - id: speed-v059-run2
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v059-20261226/results-pinned-guard-off-run2.json
    title: Crucible v0.59.0 speed-test run 2
  - id: speed-v059-run3
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-speed-v059-20261226/results-pinned-guard-off-run3.json
    title: Crucible v0.59.0 speed-test run 3
  - id: speed-v059-guard-on
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-claims-v059-20261226/results-pinned-guard-on-run1.json
    title: Crucible v0.59.0 speed-test guard-on run 1
  - id: speed-v059-guard-on-run2
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-claims-v059-20261226/results-pinned-guard-on-run2.json
    title: Crucible v0.59.0 speed-test guard-on run 2
  - id: claims-v059
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-claims-v059-20261226/claims-summary.md
    title: Crucible v0.59.0 release-claim tests on the reference machine
  - id: production-v059
    resource: file:///home/zetaphor/bench-artifacts/crucible-nemochonk-v059-20261226/version.json
    title: Crucible v0.59.0 production snapshot after upgrade
  - id: crucible-pr457
    resource: https://github.com/jaedync/crucible-strix-halo/pull/457
    title: Crucible pull request 457, bound the trunk pass memory
  - id: crucible-pr465
    resource: https://github.com/jaedync/crucible-strix-halo/pull/465
    title: Crucible pull request 465, eliminate WMMA bank conflicts and coalesce prefill expand and gather
created: 2026-12-21
---

# NemoChonk Nano 95B-A7B on 128 GB Strix Halo

NemoChonk Nano is Mistral's 95B-parameter MoE preview, also called Mistral 5
Nano Preview. It activates about 6.7B parameters per token. The [model
card](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) gives a
1M-token context window. Sigma runs it as the production model for DSH, Hypha,
and AIdleShare.

**Headline (measured on sigma):** Crucible v0.59.0 is configured for **eight
sessions at 262,144 tokens each**. A separate one-stream speed test with
thinking pinned open measured **86.311 tok/s combined median decode** and
**3,262.487 tok/s combined median 16K prefill** across three runs on
2026-12-26, and the same test with the release default thinking-loop guard on
measured **86.399 tok/s decode**. The 12-task wiki benchmark scored
**11.28/12 points** and **0.92 pass@1 (33/36 trials)** on Crucible v0.47.0. The
speed test holds that figure only with the pinned flags described under
[Reference speed benchmark](#reference-speed-benchmark).

| Property | Value |
| --- | --- |
| Model | `mistralai/NemoChonk-Nano-95B-A7B-Preview` at revision `9cd610c3f4de49ebdaed5ca745acee74757713d6` |
| Parameters | 95B total, about 6.7B active per token |
| Context | 1M native; reference production uses 262,144 tokens per session |
| Reference engine | Crucible v0.59.0 |
| Reference weights | Stock Crucible MXFP4 pack with Q4/Q5/Q6 expert tensors; 4.41 bits per weight; the optional `full-k54` trunk sidecar is off |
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

The table gives the reason for each flag. The values are starting points.

| Flag | Reference value | Reason |
| --- | --- | --- |
| `--streams` | `8` | The engine maximum for NemoChonk: the engine caps one server at eight slots, and the CLI accepts 1 to 8 |
| `--ctx` | `262144` | Context for each session. The reference pool is about 39.7 GiB with about 11 GiB of reserve, so eight 262K sessions fit beside the model on 128 GB |
| `--conversation-cache-mib` | `16384` | RAM snapshot cache. The release default 2048 holds a snapshot of at most about 81K tokens; see [RAM cache size](#ram-cache-size) |
| `--state-dir` | private path | Enables the SSD state tier. The RAM cache alone does not write states to disk, so this flag adds restart and eviction reuse |
| `--state-disk-gib` | `64` | Cap for the whole paged state store across every cache identity. It holds all eight sessions at full context |
| `--state-disk-write-gib-per-day` | `100` | SSD wear guard. The release default 300 GiB a day allows about 110 TB a year; 100 GiB a day allows about 36 TB a year |
| `--state-disk-max-temp-c` | `73` | Pauses disk spill when the drive that holds the state directory reaches 73 °C. v0.51.3 set this limit by default, and v0.51.4 and later default it to 0 (off), so pass the value explicitly |
| `--lookup` | `7` | Proposes matching tokens from the prompt ahead of MTP for copy and edit work. It is not a universal decode gain |
| `--ablate` | omitted | Opt-in runtime abliteration sidecar. It adds about 0.048 ms to each decode pass, and the file hash must match the reviewed pin; see [Abliterated mode](#abliterated-mode-opt-in) |
| `--default-thinking` | `on` | Enables reasoning for each request |
| `--min-thinking-tokens` | `0` | Disables the skip that drops thinking for a short request, so every request keeps its reasoning |
| `--thinking-answer-room` | `auto` | Ends thinking at max(1024, 15% of `max_tokens`) so that a long thought cannot use the whole output cap and return an empty reply. v0.57.0 made `auto` the release default |
| `--thinking-loop-guard` | release default `on` | Keeps the rescue for a thinking loop. On v0.57.0 a long thought cost about 13% decode, and v0.59.0 screened the GPU argmax instead, which measured 0.10% decode in the isolated test. Keep the release default. The low-effort router filter below ends thinking after 23 tokens, where a live A/B measured no difference |
| `--model-name` | model key | Crucible rejects a request whose `model` field differs from this value |
| `--host` | `127.0.0.1` | Loopback only. llama-swap runs on the same machine and proxies to it |
| `--port` | `${PORT:-10081}` | llama-swap supplies `PORT`. The fallback value serves a standalone run |
| `--allowed-host` | client-visible names | Crucible refuses with HTTP 403 a request whose Host header is not on the list, and llama-swap forwards the client Host header |
| `--no-update-check` | — | Keeps the server from checking for updates at startup. Run the updater when you choose to upgrade |

Keep the stock trunk. v0.58.2 changes `./crucible setup --model nemochonk` to
default `--nemo-trunk` to `full-k54`, a 1.88 GB trunk sidecar, and existing
configs keep `stock`. An upstream trunk panel measured the stock pack faster at
16K, with 2,618 tok/s against 2,061 tok/s for `full-k54`, so enable the sidecar
only when a quality test shows a need for it. v0.58.2 also enables a 16,384-row
prompt pass and the lossless `native_prefill` weights by default in a standard
build; set `CRUCIBLE_NEMO_TRUNK=native_prefill=off` to turn the weights off,
and use the `CRUCIBLE_EXACT=1` build only for an exactness test. v0.59.0 keeps
those defaults.

### Abliterated mode (opt-in)

Abliterated mode serves an uncensored variant of the model from the same
checkpoint and the same process. A small sidecar file holds one low-rank
projection for each of a set of residual writers, and the engine subtracts the
refusal direction of each writer from its output during the forward pass. The
NemoChonk sidecar covers 28 blocks, which is 50 sublayers, at a maximum rank
of 3. The checkpoint, the MXFP4 routed experts and the MTP-3 draft head stay
unchanged, so speculative decoding stays exact. Upstream measured an overhead
of 0.0479 ms per decode pass and a decode change of -0.36 tok/s with a
confidence interval that spans zero.

Download the pinned sidecar and check its hash:

```bash
hf download OpenUncensored/NemoChonk-Nano-95B-A7B-Uncensored abliteration_edit.safetensors \
  --revision ebe02149e9b716be26b00563031bbeed35c69ba2 \
  --local-dir ~/models/ablation/nemochonk-openuncensored
sha256sum ~/models/ablation/nemochonk-openuncensored/abliteration_edit.safetensors
# expect 29b6c8b38d933396b2500a77ba1e0b3b6dd9c976b20017ec9aa3bc589165466b
```

Add the flag to the serve command in the setup section:

```bash
  --ablate ~/models/ablation/nemochonk-openuncensored/abliteration_edit.safetensors \
```

The engine holds a table of reviewed sidecar hashes and stops with exit code 2
when the file hash is not in that table. After an upgrade, confirm that the
startup log prints `ablation (nemochonk): 28 blocks (50 sublayers, max_rank=3)`
and ends with `per request`.

The default `--ablate-mode request` keeps one process for both models. A stock
request receives no change and keeps its own prefix-cache tenant. A caller
reaches the abliterated model in one of two ways:

- Through llama-swap, add `"crucible_ablate": true` to the request body.
  `useModelName` rewrites the model name of every routed request, so the router
  cannot pass the abliterated model id.
- On a direct connection to the engine port, address the model
  `nemochonk-nano-95b-a7b-preview-ablit`. The engine also accepts `-abliterated`
  as a suffix.

`--ablate-mode all` applies the sidecar to every request in the process. Use
that mode only when every caller on that server needs the abliterated model.

A second installer, `./crucible setup --model nemochonk --abliterated yes`,
downloads the pinned sidecar to `~/.local/share/crucible/ablation` and passes
it to the server and the service. `--abliterated no` turns the mode off again.
The reference machine runs the engine under llama-swap, so its profile sets the
flag instead.

The upstream refusal evaluation at low reasoning effort found that the stock
model refused 18 of 20 harmful prompts and the abliterated model refused none.
On benign prompts the mean reply length stayed close to stock, at 569 tokens
against 559. An abliterated model answers requests that the stock model
refuses. Use it on your own machine only, and add controls before other people
can reach it. The sidecar carries the Mistral 5 Ecosystem Open-Weight License.

A llama-swap profile can use these fields:

```yaml
proxy: "http://127.0.0.1:${PORT}"
checkEndpoint: /health
useModelName: "nemochonk-nano-95b-a7b-preview"
aliases:
  - "nemochonk-nano"
cmdStop: "/bin/sh -c 'kill -TERM ${PID}; i=0; while kill -0 ${PID} 2>/dev/null; do i=$((i+1)); if [ $i -ge 120 ]; then kill -KILL ${PID}; fi; sleep 1; done; exit 0'"
filters:            # optional policy choice; see below
  setParams:
    reasoning_effort: low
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

The reference router forces `reasoning_effort: low` with that filter. Crucible
has no server flag for a default reasoning effort, so the filter is the only
place to set one. A similar filter is optional, and it overrides client
selections, including an explicit request for high effort. Treat it as a
policy choice rather than a serving requirement. It also explains why the
reference server keeps the thinking-loop guard at its default: at low effort
NemoChonk ends its thought after 23 reasoning tokens, where a live A/B
measured 99.960 tok/s with the guard and 99.996 tok/s without it. The benchmark
speed test did not use this router filter, and the quality benchmark used
medium reasoning effort. Those measurements therefore do not describe live
low-effort traffic exactly.

### Cache and memory behavior

#### RAM cache size

The reference profile sets `--conversation-cache-mib 16384`. A cache snapshot
holds the whole prompt state. NemoChonk has recurrent layers, so the engine
cannot rewind a session to an arbitrary token. A request that differs from the
last prompt of a session resumes from the longest stored snapshot that matches
it.

The engine documentation gives about 26.5 KB for each token plus about 150 MB
for each snapshot. A 140,000-token conversation therefore needs about 3.9 GB,
and a full 262,144-token conversation needs about 7.1 GB. The release default
of 2 GiB holds a snapshot of at most about 81,000 tokens. On the reference
machine, a client that made one extra call after each answer meant that the
next real request did not match the last prompt. Two such requests each
resumed from the 81,574-token snapshot and computed about 58,000 tokens again,
which took 41 to 46 seconds before the first token.

A 16 GiB cache holds about four 140,000-token snapshots or two at the full
context. Older snapshots move to the SSD tier. The memory budget on the
reference machine is:

| Item | Memory |
| --- | ---: |
| NemoChonk Nano without the cache (8 × 262,144 positions, vision on) | 57.8 GiB |
| Conversation cache | 16.0 GiB |
| Operating system, containers, router, desktop and agent sessions | about 14 GiB |
| Three sandboxed desktop sessions at their limit | 9.75 GiB |
| Free in the worst case | about 27 GiB |

The free memory is three times the 9 GiB start-time reserve that the engine
requires. The table predates v0.58.2, whose default `native_prefill` weights
add 4,480 MiB to the resident set. After the v0.58.2 upgrade, with the model
loaded and idle, the reference machine reported 78 GiB of memory in use and
46 GiB available. A RAM cache for all eight sessions at the full context needs
about 53 GiB, which does not fit. A cache above about 32 GiB leaves less than
the reserve free while the other workloads run at their limit. Before you start
another large model, check the free memory: a 27B model at Q6 needs about 22 to
25 GiB.

v0.59.0 trims the engine allocation by about 5 GiB. The release notes credit
PR #457 and quote an idle drop from 59,912 to 54,918 MiB with vision off and
from 63,770 to 58,628 MiB with vision on. On a machine with a desktop, the raw
GTT counter includes the desktop, which measured 6,820 MiB with no engine
running here. Subtract that baseline before you compare with the upstream
figures. The upstream measurement command uses one stream, a 147,456-token
context, vision off and the `full-k54` trunk; on the reference machine the raw
counter fell from 66,714 to 61,721 MiB, which is 59,894 to 54,901 MiB for the
engine alone, a trim of 4,993 MiB. The stock trunk with vision on at 40,960
context and one stream measured 58,633 MiB for the engine alone, against
58,628 MiB upstream. The reference production profile, with eight 262K
sessions, vision on, the ablation sidecar and a 16 GiB cache, measured 67,189
MiB raw and 60,369 MiB for the engine alone. The raw counter therefore stays
above 55 GiB while a desktop runs, even though the engine allocation is below
it.

#### SSD state tier

`--state-dir` enables the SSD tier, and `--state-disk-gib 64` caps it. Since
v0.57.0 the cap covers all cache identities together, which closes
[Crucible issue #344](https://github.com/jaedync/crucible-strix-halo/issues/344).
Before v0.57.0 the cap applied to each identity separately, and the reference
machine held 113 GiB of paged cache under the same 64 GiB setting. The
[optional cleanup timer](crucible-guard/README.md) covered those older versions;
do not install it on v0.57.0 or later.

The engine removes a stale identity on its own. Each configuration, which
includes the engine version, the model pack and the flags, stores its pages in
its own folder under `kv_pages_v1/`, and pages in another folder do not match.
Before a write, the engine sums its own bytes, the bytes in the other identity
folders and the waiting write. When that total would pass the cap, the engine
removes the other identity folders until the total fits, and the log records
`state_disk remove_dir dir=kv_pages_v1/… reason=cap`. Paged folders have no age
rule, so a folder from an older configuration stays until the cap needs the
space. This removal changes no reply. A later request that needs those pages
computes them again.

The 64 GiB store holds all eight sessions at the full context. A
250,000-token state restores from the drive in about 1.3 seconds, against about
140 seconds to compute it again.

#### Daily write budget and temperature limit

The `kv-pool` reply reports `written_today_bytes`, which counts the payload
bytes that the spill tier wrote to the drive on the current local calendar
day. Each finished write adds its payload size to the count. For NemoChonk a
page is 411,904 bytes and a checkpoint is 31,666,176 bytes. All engines that
share one state folder share one count through a single line in
`kv_pages_v1/write-ledger`, and an engine reads that line at startup. The count
therefore survives restarts and engine upgrades, and it returns to zero when
the local date changes.

`--state-disk-write-gib-per-day 100` sets the limit at 107,374,182,400 bytes.
The release default is 300 GiB a day, which allows about 110 TB a year. The
reference machine uses a 1 TB Crucial P310 drive, whose expected endurance
rating is 220 TB written over five years, or 44 TB a year; the data sheet of
that drive was not checked. The limit of 100 GiB a day allows about 36 TB a
year. Check the endurance rating of your own drive before you raise the value.

When the count reaches the limit, the engine refuses each spill write and
increments `dropped_write_cap` in `kv-pool`. The cached pages stay in RAM only,
so a later request that needs them pays a cold prefill until the local day
changes. The reference machine showed this state on 2026-12-25, with
`written_today_bytes` at 107,373,952,256, which left 230,144 bytes, less than
one page, and `dropped_write_cap` at 1028. That is the wear guard at the end of
its budget, not a fault.

`--state-disk-max-temp-c 73` pauses spill when the drive that holds the state
directory reaches 73 °C. The `kv-pool` reply reports the measured temperature
as `nvme_temp_c` and the count of refused writes as `dropped_thermal`.

#### Session resume

NemoChonk has recurrent layers. Crucible cannot rewind a session to an arbitrary
token. It resumes from the longest stored snapshot that matches the next prompt.
A direct API check sent the same 8,096-token prompt twice. The second request
reported `cached_tokens: 8096` and 0.0021 seconds of prefill.

Warm reuse depends on a non-zero conversation cache. With
`--conversation-cache-mib 0` every repeated 32K request reported
`cached_tokens: 0` and a full prefill of about 10.0 seconds. v0.59.0 also
returns a warm 32K request sooner than v0.58.2: time to first token fell from
432.2 to 270.6 ms with 276 new tokens, from 491.1 to 316.4 ms with 493 new
tokens, and from 683.4 to 490.7 ms with 968 new tokens, which is 28% to 37%
less. The non-prefill overhead was 3.6 to 6.5 ms.

The dynamic KV pool allocates memory on demand and shares identical pages
between sessions. The eight-session health report confirms capacity, but it is
not a measurement of eight simultaneously generating streams. The per-session
decode rate at eight active streams remains unmeasured.

## Reference speed benchmark

The harness in [`crucible-bench/bench.py`](crucible-bench/bench.py) defines the
protocol. It runs one stream with a 40,960-token server context, thinking on,
and no conversation cache. A run makes one warmup request, two cold 16K prefill
requests, and six 256-token decode requests across two prompt families with
three trials each. Each cell reported reasoning on. The tests ran from
2026-12-18 through 2026-12-25 UTC.

Two protocol eras meet in this table. Through v0.56.0 the release defaults kept
thinking open for the whole decode cell, so the command needed no extra flags.
v0.57.0 changed two defaults:

- `--thinking-answer-room auto` ends thinking at the first token of a 256-token
  cell, because `auto` reserves room for the answer.
- `--thinking-loop-guard on` applies thinking-only DRY logit suppression while
  thinking is open, which costs about 13% decode.

The v0.57.0 and v0.58.2 rows below therefore pin `--thinking-answer-room 0
--thinking-loop-guard off`. Compare rows only inside one era. The
[harness README](crucible-bench/README.md) holds the server command for each
version.

| Crucible version | Protocol | Median decode (tok/s) | Median 16K prefill (tok/s) |
| --- | --- | ---: | ---: |
| v0.47.0 | Release defaults | 73.395 | 2,422.57 |
| v0.50.0 | Release defaults | 76.876 | 2,425.87 |
| v0.51.0 | Release defaults | 76.575 | 2,423.75 |
| v0.51.2 | Release defaults | 76.939 | 2,430.63 |
| v0.51.3 | Release defaults | 76.885 | 2,430.05 |
| v0.51.4 | Release defaults, run 1 | 76.774 | 2,388.23 |
| v0.51.4 | Release defaults, run 2 | 77.001 | 2,423.45 |
| v0.51.6 | Release defaults | 76.876 | 2,442.09 |
| v0.53.0 | Release defaults | 86.407 | 2,425.51 |
| v0.56.0 | Release defaults | 87.075 | 2,464.85 |
| v0.57.0 | Answer room 0, guard off | 87.004 | 2,475.26 |
| v0.57.0 | Answer room 0, guard on, three runs | 75.47 | 2,447.50 |
| v0.58.2 | Answer room 0, guard off, three runs | 84.259 | 2,951.894 |
| v0.59.0 | Answer room 0, guard off, three runs | **86.311** | **3,262.487** |
| v0.59.0 | Answer room 0, guard on, two runs | 86.399 | 3,255.713 |

Sigma skipped v0.51.1, v0.51.5, v0.52.0, v0.54.0, v0.55.0, v0.58.0 and
v0.58.1. The v0.50.0 upgrade raised median decode by 4.7% over v0.47.0 and left
prefill nearly unchanged. The v0.51.x releases stayed within normal trial
variation; the first v0.51.4 prefill median was an outlier, and the second run
returned to the earlier range. The v0.53.0 upgrade raised median decode by 12.4%
over v0.51.6, which the release notes credit to an in-place reorder of the
routed-expert `W2` weights and a skip for exact zero ReLU-squared activations.
Later releases through v0.56.0 stayed within about 1%. v0.59.0 raised median
decode by 2.44% and median 16K prefill by 10.52% over v0.58.2.

### v0.59.0 runs and release-claim tests

The three v0.59.0 runs of 2026-12-26 measure run medians of **86.513**,
**86.056** and **86.221 tok/s decode** and **3,265.580**, **3,175.627** and
**3,285.406 tok/s 16K prefill**. Across all cells the combined medians are
**86.311 tok/s decode** over 18 cells and **3,262.487 tok/s prefill** over six
cells. Against v0.58.2 the changes are **+2.44% decode** and **+10.52%
prefill**; against the v0.57.0 guard-off run they are **-0.80% decode** and
**+31.80% prefill**.

Two runs with the release default `--thinking-loop-guard on`, and the answer
room still pinned to 0, measure 86.411 and 86.394 tok/s decode and 3,259.417
and 3,250.357 tok/s prefill. Those combine to **86.399 tok/s decode** and
**3,255.713 tok/s prefill**, so the guard costs 0.10% decode and 0.21% prefill
on v0.59.0 against 13.3% decode on v0.57.0. The release notes describe a GPU
argmax screening in the guard and publish per-family scores for other models.
A bootstrap profile can keep the release default.

The release also makes memory and prefill claims. These are the measured
results on the reference machine:

- **Engine memory.** PR #457 claims an idle drop from 59,912 to 54,918 MiB with
  vision off. The reference machine matches that figure for the engine
  allocation after you subtract the desktop baseline; see [RAM cache
  size](#ram-cache-size) for the method and the numbers.
- **Cold prefill.** PR #465 claims 3,136.36, 3,388.70, 3,275.02 and 3,048.24
  tok/s at 4K, 16K, 32K and 128K on the command with one stream, a 147,456-token
  context, vision off and the `full-k54` trunk. The same command on the
  reference machine measured 2,675.34, 3,165.14, 3,162.04 and 2,967.94 tok/s,
  which is 14.70%, 6.60%, 3.45% and 2.63% lower. Treat the upstream cold-prefill
  figures as an upper bound and re-measure on your own machine.
- **Warm prefill.** Warm 32K time to first token fell by 28% to 37% against
  v0.58.2; see [Session resume](#session-resume).
- **Not tested.** This page did not measure the claim that a new prompt can
  start between slow decode rounds, and it did not measure the tool-call,
  Responses API or shutdown fixes.

### v0.57.0 and v0.58.2 runs

The three v0.58.2 runs of 2026-12-25 measure run medians of **84.270**,
**84.263** and **84.252 tok/s decode** and **2,959.949**, **2,901.042** and
**2,950.999 tok/s 16K prefill**. Across all cells the combined medians are
**84.259 tok/s decode** over 18 cells and **2,951.894 tok/s prefill** over six
cells. Decode holds within 0.02 tok/s between runs; prefill spreads 2.0%.
Against the v0.57.0 guard-off run the changes are **+19.26% prefill** and
**-3.16% decode**.

The server log records one prefill pass for each 16K cell with
`chunk_rows: 16153`, where the v0.57.0 log records four passes of at most 4,096
rows. v0.58.2 raises the prompt pass to 16,384 rows and enables the lossless
`native_prefill` weights by default in a standard build, so the single pass
fits that change. The release notes give no decode figure for the `Q8_G64`
routed-expert change from v0.58.0, so this page does not attribute the decode
change to a specific release change.

The v0.57.0 runs of 2026-12-24 measure **87.004 tok/s** decode and **2,475.26
tok/s** prefill with the pinned flags. Three runs with the guard on measure
75.440 to 75.499 tok/s decode, which is 13.3% below the guard-off figure. The
guard lowers draft proposals per cell to 183 through 206 and raises the pass
count, so the cost comes from weaker MTP acceptance during thinking rather than
from prefill. The documented command with release defaults is not comparable:
the `auto` answer room closed thinking at the first token in every cell, and
that run measured 98.858 tok/s decode over cells that held about 25 thinking
tokens and 231 answer tokens.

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
not compare 36.83 tok/s with the isolated test's 84.259 tok/s engine decode.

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
curl -s "http://127.0.0.1:10080/upstream/$MODEL/v1/crucible/version"
curl -s "http://127.0.0.1:10080/upstream/$MODEL/v1/identity" \
  | jq '{lookup, streams, thinking_loop_guard, thinking_answer_room, conversation_cache_mib}'
curl -s "http://127.0.0.1:10080/upstream/$MODEL/v1/crucible/kv-pool" \
  | jq '{sessions, spill}'
```

The reference health endpoint reports `sessions: 8` and `context: 262144`. On a
new machine, verify the session count and context that your profile requested.
`GET /v1/identity` exists since v0.57.0 and reports the effective runtime flags;
the reference profile reports `lookup: 7`, `streams: 8`,
`conversation_cache_mib: 16384` and `thinking_loop_guard: true`. A
`thinking_answer_room` value of `null` means `auto`. The `spill` block of the
KV-pool reply reports whether the SSD tier is enabled, the measured drive
temperature as `nvme_temp_c`, the limit as `nvme_throttle_c`, and the refused
write counts as `dropped_thermal` and `dropped_write_cap`.

Unload the production profile before starting a separate benchmark server.
Both servers need most of the 128 GB unified memory.

```bash
curl -X POST "http://127.0.0.1:10080/api/models/unload/$MODEL"
```

The isolated speed test uses this server command. On v0.57.0 and later, pass
the two pinned flags; on an older release, omit `--thinking-loop-guard off`.

```bash
cd ~/crucible
./build/crucible serve nemochonk --streams 1 --ctx 40960 \
  --conversation-cache-mib 0 --default-thinking on --min-thinking-tokens 0 \
  --thinking-answer-room 0 --thinking-loop-guard off \
  --port 8788 --no-update-check
```

Then run the harness. [`crucible-bench/bench.py`](crucible-bench/bench.py) is
the exact script that produced the table above, and
[crucible-bench/README.md](crucible-bench/README.md) documents its environment
variables. It needs the Crucible source checkout for its HTTP client, so keep
the checkout at the tag you test. Record the engine version, context, reasoning
settings, cache size and stream count with each result, and use a different
output file for each run. The reference quality benchmark used two streams,
262,144 context, a 2 GiB conversation cache, and the Docker host-gateway
address. Restore the llama-swap profile after the benchmark. Do not leave both
large servers running together.

To upgrade Crucible, stop the backend first. The updater replaces files in
place, while a running backend keeps the old binary, and a router that restarts
a stopped profile can start the server in the middle of the file replacement,
so stop the router service for the whole window if you have such a monitor.

```bash
cd ~/crucible
./crucible update --yes
./build/crucible --version
```

Then start the profile again. Verify the running version through
`GET /v1/crucible/version` and `GET /v1/identity`, check `/health` and the KV
pool, and send a chat completion before returning clients to the route. Check
`written_today_bytes` and `dropped_write_cap` after the first spill traffic of
the day; the state folder carries the count of a previous engine installation.
The v0.59.0 upgrade changes no profile flag, so a profile from v0.57.0 or later
needs no edit.

## Reference-machine artifacts

These paths document the measurements above. They are not required to install
or run the model on another machine.

- Latest speed test:
  `~/bench-artifacts/crucible-nemochonk-speed-v059-20261226/`
  (`results-pinned-guard-off-run1.json`, `results-pinned-guard-off-run2.json`,
  `results-pinned-guard-off-run3.json`, `server-command.txt` and server logs).
- Guard-on runs and release-claim tests:
  `~/bench-artifacts/crucible-nemochonk-claims-v059-20261226/`
  (`results-pinned-guard-on-run1.json`, `results-pinned-guard-on-run2.json`,
  `claims-summary.md`, `cold-prefill.json`, `warm-tail-sweep-v0590.json` and
  `warm-tail-sweep-v0582.json`).
- Earlier speed tests: `~/bench-artifacts/crucible-nemochonk-speed-*/`.
- Reference quality benchmark:
  `~/bench-artifacts/llm-wiki-bench/20261218-155109-local-nemochonk-nano-crucible/`.
- GufoChonk speed test:
  `~/bench-artifacts/nemochonk-nano-gufochonk-production-20261217-2212/`.
- Latest production snapshot: `~/bench-artifacts/crucible-nemochonk-v059-20261226/`.
- Earlier production snapshot:
  `~/bench-artifacts/crucible-nemochonk-v0582-20261225/`, including
  `kv-pool-after-days-writes.json` and `kv-pages-v1-write-ledger.txt`.
- Benchmark code and model file: `~/Code/llm-wiki-bench/`, including
  `models/nemochonk-nano-crucible.yaml`.
- Reference engine: `~/crucible` at v0.59.0.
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
