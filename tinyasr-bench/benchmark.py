#!/usr/bin/env python3
"""Run tinyASR offline or streaming benchmarks with user-supplied audio."""

from __future__ import annotations

import argparse
import gzip
import json
import re
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMIT = "39021c5372df3d311c9968583c60331e03ab097b"
MODEL_BASE = f"https://raw.githubusercontent.com/dkaraush/tinyasr/{COMMIT}/models/"
MODEL_NAMES = {
    "en-es-it-pt": "en-es-it-pt.tzf",
    "zh": "zh.tzf",
}


def download_models(work: Path) -> dict[str, Path]:
    directory = work / "models"
    directory.mkdir(parents=True, exist_ok=True)
    names = [*MODEL_NAMES.values(), "silero_vad.onnx"]
    for name in names:
        destination = directory / name
        if destination.exists():
            continue
        compressed = directory / f"{name}.gz"
        with urllib.request.urlopen(MODEL_BASE + name + ".gz", timeout=60) as response:
            compressed.write_bytes(response.read())
        with gzip.open(compressed, "rb") as source, destination.open("wb") as target:
            target.write(source.read())
    return {name: directory / name for name in names}


def convert_audio(audio: Path, destination: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(audio), "-ac", "1", "-ar", "16000",
            "-f", "f32le", str(destination),
        ],
        check=True,
    )


def build_harness() -> None:
    binaries = [
        ROOT / "target/release/tinyasr-strix-halo-bench",
        ROOT / "target/release/stream",
    ]
    if not all(binary.exists() for binary in binaries):
        subprocess.run(
            ["cargo", "build", "--release", "--manifest-path", str(ROOT / "Cargo.toml")],
            check=True,
        )


def metrics(stdout: str) -> dict[str, float]:
    values: dict[str, float] = {}
    for item in stdout.strip().split():
        key, value = item.split("=", 1)
        values[key] = float(value)
    return values


def normalize_english(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = text.replace("'", "")
    return re.sub(r"\s+", " ", text).strip()


def chinese_characters(text: str) -> list[str]:
    return re.findall(r"[\u4e00-\u9fff]", text)


def edit_distance(reference: list[str], hypothesis: list[str]) -> int:
    previous = list(range(len(hypothesis) + 1))
    for i, ref_item in enumerate(reference, 1):
        current = [i]
        for j, hyp_item in enumerate(hypothesis, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (ref_item != hyp_item),
            ))
        previous = current
    return previous[-1]


def score(reference: str, hypothesis: str, metric: str) -> tuple[float, int, int, int]:
    if metric == "wer":
        ref = normalize_english(reference).split()
        hyp = normalize_english(hypothesis).split()
    else:
        ref = chinese_characters(reference)
        hyp = chinese_characters(hypothesis)
    edits = edit_distance(ref, hyp)
    value = edits / len(ref) if ref else float(bool(hyp))
    return value, edits, len(ref), len(hyp)


def common_arguments() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--audio", type=Path, required=True, help="input audio file")
    parser.add_argument("--reference", type=Path, required=True, help="UTF-8 reference transcript")
    parser.add_argument("--lang", choices=["en", "zh"], required=True)
    parser.add_argument("--model", choices=sorted(MODEL_NAMES), required=True)
    parser.add_argument("--metric", choices=["wer", "cer"], required=True)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--beam", type=int, default=4)
    parser.add_argument("--work-dir", type=Path, default=Path("work"))
    parser.add_argument("--out", type=Path, default=Path("results.json"))
    return parser


def run(args: argparse.Namespace, mode: str) -> None:
    work = args.work_dir
    work.mkdir(parents=True, exist_ok=True)
    models = download_models(work)
    pcm = work / "audio.f32"
    hypothesis_path = work / f"{mode}.txt"
    convert_audio(args.audio, pcm)
    build_harness()
    if mode == "offline":
        command = [
            str(ROOT / "target/release/tinyasr-strix-halo-bench"),
            str(models[MODEL_NAMES[args.model]]), str(models["silero_vad.onnx"]),
            args.lang, str(pcm), str(args.threads), str(args.beam), str(hypothesis_path),
        ]
    else:
        command = [
            str(ROOT / "target/release/stream"),
            str(models[MODEL_NAMES[args.model]]), str(models["silero_vad.onnx"]),
            args.lang, str(pcm), str(args.threads), str(args.beam), str(hypothesis_path), mode,
        ]
    completed = subprocess.run(command, check=True, capture_output=True, text=True)
    values = metrics(completed.stdout)
    hypothesis = hypothesis_path.read_text().strip()
    reference = args.reference.read_text().strip()
    score_value, edits, ref_count, hyp_count = score(reference, hypothesis, args.metric)
    duration = values["duration_s"]
    wall_s = values.get("wall_s")
    result = {
        "source": "https://github.com/dkaraush/tinyasr",
        "source_commit": COMMIT,
        "mode": mode,
        "language": args.lang,
        "model": MODEL_NAMES[args.model],
        "metric": args.metric,
        "score": score_value,
        "edits": edits,
        "reference_units": ref_count,
        "hypothesis_units": hyp_count,
        "duration_s": duration,
        "inference_s": values.get("inference_s"),
        "wall_s": wall_s,
        "rtf": values.get("inference_s", 0.0) / duration,
        "wall_rtf": wall_s / duration if wall_s is not None else None,
        "threads": args.threads,
        "beam": args.beam,
        "chunk_ms": values.get("chunk_ms"),
        "partial_events": values.get("partial_events"),
        "nonempty_partial_events": values.get("nonempty_partial_events"),
        "first_partial_lag_s": values.get("first_partial_lag_s"),
        "final_lag_s": values.get("final_lag_s"),
        "hypothesis": hypothesis,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    offline = subparsers.add_parser("offline", parents=[common_arguments()])
    offline.set_defaults(mode="offline")
    stream = subparsers.add_parser("stream", parents=[common_arguments()])
    stream.add_argument("--stream-mode", choices=["fast", "realtime"], default="fast")
    stream.set_defaults(mode="stream")
    args = parser.parse_args()
    run(args, args.stream_mode if args.command == "stream" else "offline")


if __name__ == "__main__":
    main()
