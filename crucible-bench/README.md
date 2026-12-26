# NemoChonk speed harness

[`bench.py`](bench.py) runs the isolated speed test used for every Crucible
number on the [NemoChonk Nano page](../strix-halo-model-nemochonk-nano.md). It
measures one stream with thinking on, a 40,960-token server context, and no
conversation cache. The run makes one warmup request, two cold 16K prefill
requests, and six 256-token decode requests across two prompts with three
trials each.

The harness imports Crucible's own HTTP client from
`tools/repro/bench_http.py` in the Crucible source checkout, so keep that
checkout at the release you test.

## Run the server

Unload the production profile first if you run it on a machine that serves the
model. Both servers need most of the 128 GB unified memory.

```bash
cd ~/crucible
./build/crucible serve nemochonk --streams 1 --ctx 40960 \
  --conversation-cache-mib 0 --default-thinking on --min-thinking-tokens 0 \
  --thinking-answer-room 0 --thinking-loop-guard off \
  --port 8788 --no-update-check
```

The two pinned flags keep thinking open for the whole decode cell. Since
v0.57.0 the release defaults close it: `--thinking-answer-room auto` reserves
room for the answer and ends thinking at the first token of a 256-token cell,
and `--thinking-loop-guard on` cost about 13% decode on v0.57.0 and 0.10% on
v0.59.0. Release versions before v0.57.0 have no loop guard flag; omit
`--thinking-loop-guard off` for those versions. A run whose cells close
thinking early measures a different workload, so do not compare it with this
protocol.

## Run the harness

Start the server from the previous section and wait for its health endpoint
before you run the harness.

```bash
python3 bench.py
```

The script reads these environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `CRUCIBLE_DIR` | `~/crucible` | Crucible source checkout that provides `tools/repro/bench_http.py` |
| `PORT` | `8788` | Port of the benchmark server |
| `OUT` | `results.json` | Result file path, relative to the current directory |
| `SERVER_COMMAND` | the command above | Server command text recorded in the result metadata |

Each run writes one JSON file and prints the summary. Use a different `OUT`
value for each run so that repeats do not overwrite each other. The result
file records every cell, the summary medians, the `/v1/identity` reply when the
release has that endpoint, and the list of cells that produced no reasoning
text.
