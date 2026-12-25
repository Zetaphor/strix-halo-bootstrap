#!/usr/bin/env python3
"""Reasoning-on NemoChonk speed test on Crucible.

Protocol: one stream, a 40,960-token server context, thinking on, and no
conversation cache. The run makes one warmup request, two cold 16K prefill
requests, and six 256-token decode requests across two prompts with three
trials each. Every request enables thinking.

The results compare across releases only while thinking stays open for the
whole decode cell. Since v0.57.0 the release defaults close thinking early,
so the server command pins two values:

  --thinking-answer-room 0    the release default "auto" reserves room for the
                              answer and closes thinking at the first token of
                              a 256-token cell
  --thinking-loop-guard off   the loop guard costs about 13% decode while
                              thinking is open

Server expected (port matches PORT, default 8788):

  cd "$CRUCIBLE_DIR" && ./build/crucible serve nemochonk \\
      --streams 1 --ctx 40960 --conversation-cache-mib 0 \\
      --default-thinking on --min-thinking-tokens 0 \\
      --thinking-answer-room 0 --thinking-loop-guard off \\
      --port 8788 --no-update-check

The harness imports Crucible's own HTTP client from tools/repro/bench_http.py
in the source checkout at CRUCIBLE_DIR, so keep that checkout at the tag you
test. Release versions before v0.57.0 have no loop guard flag; omit
--thinking-loop-guard off for those versions.

Environment:
  CRUCIBLE_DIR    Crucible source checkout (default ~/crucible)
  PORT            server port (default 8788)
  OUT             result path (default results.json in the current directory)
  SERVER_COMMAND  command text recorded in the result metadata
"""
import json
import os
import statistics
import sys
import time
from pathlib import Path

CRUCIBLE_DIR = Path(os.environ.get("CRUCIBLE_DIR", "~/crucible")).expanduser()
sys.path.insert(0, str(CRUCIBLE_DIR))
from tools.repro.bench_http import Client

PORT = int(os.environ.get("PORT", "8788"))
OUT = Path(os.environ.get("OUT", "results.json"))
SERVER_COMMAND = os.environ.get(
    "SERVER_COMMAND",
    "build/crucible serve nemochonk --streams 1 --ctx 40960 "
    "--conversation-cache-mib 0 --default-thinking on --min-thinking-tokens 0 "
    "--thinking-answer-room 0 --thinking-loop-guard off --port 8788 "
    "--no-update-check",
)

PREFILL_LINE = (
    "Architecture review note on distributed consensus, cache coherency, "
    "lock-free queues, memory ordering, and kernel scheduling in modern "
    "heterogeneous compute nodes. "
)
DECODE_PROMPTS = [
    (
        "ring-buffer",
        "You are a systems performance engineer. Write a complete, self-contained "
        "C++20 lock-free SPSC ring buffer with cache-line padding, acquire-release "
        "memory ordering, and batch push/pop.",
    ),
    (
        "merkle-tree",
        "Write a detailed technical design and Python implementation of an "
        "incremental Merkle tree and content-addressed chunk store for a "
        "distributed build cache.",
    ),
]


def make_prefill_prompt(run):
    tier = "16K"
    n = {"4K": 112, "16K": 448, "32K": 896}[tier]
    prompt = "\n".join(f"[{tier}R{run}:{i:04d}] {PREFILL_LINE}" for i in range(n))
    return prompt + "\nSummarize the key themes in three concise bullets."


def request(prompt, max_tokens, seed, *, spec=None, temperature=None):
    body = {
        "model": None,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "seed": seed,
        "enable_thinking": True,
        "stream": True,
        "stream_options": {"include_usage": True},
        "return_token_ids": True,
    }
    if spec is not None:
        body["spec"] = spec
    if temperature is not None:
        body["temperature"] = temperature
    return body


def summarize(row, started):
    events = row["events"]
    n = row["completion_tokens"]
    first = row["first_token_s"]
    decode_seconds = None
    decode_tps = None
    if n >= 2 and len(events) >= 2:
        decode_seconds = events[-1] - events[0]
        if decode_seconds > 0:
            decode_tps = (n - 1) / decode_seconds
    return {
        "prompt_tokens": row["prompt_tokens"],
        "completion_tokens": n,
        "cached_tokens": row["cached_tokens"],
        "first_token_s": first,
        "decode_seconds": decode_seconds,
        "decode_tps": decode_tps,
        "finish": row["finish"],
        "reasoning_closed_at": row.get("closed_at"),
        "reasoning_chars": len(row.get("reasoning") or ""),
        "content_chars": len(row.get("content") or ""),
        "request_seconds": row["end"] - started,
    }


def main():
    results = {
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "server": {
            "command": SERVER_COMMAND,
            "default_thinking": "on",
            "enable_thinking": True,
            "min_thinking_tokens": 0,
            "thinking_answer_room": "pinned 0",
            "thinking_loop_guard": "pinned off",
            "sampling": "server's NemoChonk Normal-T defaults",
            "reasoning_effort": "none supplied (server default)",
            "lookup": "server default (NemoChonk CLI default is 0 unless --lookup is passed)",
            "context": 40960,
            "streams": 1,
            "conversation_cache_mib": 0,
        },
        "warmup": None,
        "prefill": [],
        "decode": [],
    }

    client = Client(PORT, "crucible")
    health = client.json("/health")
    results["health"] = health
    for key, path in (("version", "/v1/crucible/version"), ("identity", "/v1/identity")):
        try:
            results[key] = client.json(path)
        except Exception:
            pass
    models = client.json("/v1/models")
    ids = [item["id"] for item in models.get("data", [])]
    results["model_ids"] = ids
    if not ids:
        raise RuntimeError("No model IDs from /v1/models")
    model = ids[0]
    client.model = model
    results["model"] = model

    # Warm the engine with thinking on.
    t0 = time.monotonic()
    body = request("Hello.", 1280, 1)
    body["model"] = model
    warm = client.chat(body, "crucible-warmup")
    results["warmup"] = summarize(warm, t0)

    # Cold 16K prefill, using the Crucible README prompt generator. max_tokens
    # is high enough to keep thinking on (min_thinking_tokens=0 also disables
    # the skip).
    for run in (1, 2):
        t0 = time.monotonic()
        body = request(make_prefill_prompt(run), 1280, 500 + run - 1, spec=0, temperature=0)
        body["model"] = model
        row = client.chat(body, f"crucible-prefill-16k-r{run}")
        record = summarize(row, t0)
        record.update({"run": run, "tps": row["prompt_tokens"] / row["first_token_s"] if row["first_token_s"] else None})
        results["prefill"].append(record)
        print(json.dumps({"kind": "prefill", "run": run, **record}), flush=True)

    # Single-stream Normal-T decode, 3 trials per README prompt, thinking on.
    for prompt_name, prompt in DECODE_PROMPTS:
        results["decode"].append({"prompt": prompt_name, "runs": []})
        for trial in range(3):
            t0 = time.monotonic()
            body = request(prompt, 256, 100 + (10 if prompt_name == "merkle-tree" else 0) + trial)
            body["model"] = model
            row = client.chat(body, f"crucible-decode-{prompt_name}-{trial}")
            record = summarize(row, t0)
            record.update({"prompt": prompt_name, "trial": trial})
            results["decode"][-1]["runs"].append(record)
            print(json.dumps({"kind": "decode", "prompt": prompt_name, "trial": trial, **record}), flush=True)

    prefill_tps = [r["tps"] for r in results["prefill"] if r["tps"]]
    all_decode = [r["decode_tps"] for group in results["decode"] for r in group["runs"] if r["decode_tps"]]
    per_prompt = {}
    for group in results["decode"]:
        rates = [r["decode_tps"] for r in group["runs"] if r["decode_tps"]]
        per_prompt[group["prompt"]] = {"median_tps": statistics.median(rates) if rates else None,
                                       "rates": rates}
    cells = list(results["prefill"]) + [r for group in results["decode"] for r in group["runs"]]
    no_reasoning = [
        cell.get("prompt") or f"prefill-{cell.get('run')}"
        for cell in cells
        if not cell.get("reasoning_chars")
    ]
    results["summary"] = {
        "prefill_16k_tps_median": statistics.median(prefill_tps) if prefill_tps else None,
        "prefill_16k_tps_rates": prefill_tps,
        "decode_tps_median": statistics.median(all_decode) if all_decode else None,
        "decode_tps_mean": statistics.mean(all_decode) if all_decode else None,
        "decode_tps_rates": all_decode,
        "decode_by_prompt": per_prompt,
        "all_runs_had_reasoning": not no_reasoning,
        "cells_without_reasoning": no_reasoning,
    }
    results["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results["summary"], indent=2))
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
