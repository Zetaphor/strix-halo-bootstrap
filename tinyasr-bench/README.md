# tinyASR benchmark harness

This directory contains a standalone native harness for the public
[dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) project at commit
`39021c5372df3d311c9968583c60331e03ab097b`. The Cargo manifest fetches that
commit directly from the public repository; no source checkout is required in
advance. The [measurement page](../strix-halo-tinyasr.md) records the Strix Halo
results and test conditions.

## Requirements

- Rust and Cargo with edition 2024 support.
- FFmpeg for conversion to mono, 16 kHz, little-endian float32 audio.
- Python 3.11 or newer for the driver and scoring.
- A CPU-only environment. The harness does not use a GPU.

The driver downloads the English, Chinese, and Silero VAD model files from the
public upstream repository. It does not include audio, reference transcripts,
or downloaded models in this repository.

## Offline benchmark

From this directory, run:

```bash
python3 benchmark.py offline \
  --audio audio.wav \
  --reference reference.txt \
  --lang en \
  --model en-es-it-pt \
  --metric wer \
  --threads 8 \
  --beam 4 \
  --out results.json
```

Use `--lang zh --model zh --metric cer` for the Chinese model and metric. The
offline command uses the full-context `Transcription` API. The beam width and
thread count are explicit arguments.

## Streaming benchmark

Run fast delivery first:

```bash
python3 benchmark.py stream \
  --stream-mode fast \
  --audio audio.wav \
  --reference reference.txt \
  --lang en \
  --model en-es-it-pt \
  --metric wer \
  --threads 8 \
  --beam 4 \
  --out fast-results.json
```

Run real-time delivery with a different output path:

```bash
python3 benchmark.py stream \
  --stream-mode realtime \
  --audio audio.wav \
  --reference reference.txt \
  --lang en \
  --model en-es-it-pt \
  --metric wer \
  --threads 8 \
  --beam 4 \
  --out realtime-results.json
```

Streaming uses the `Session` API with the model's 320 ms chunks, beam width 4,
`low_cpu=false`, and no context biasing. Fast mode measures compute time only.
Realtime mode schedules chunk delivery at real time, so its wall RTF includes
scheduled delivery and host scheduling delays. First-partial and final lag are
reported in seconds in the JSON output.

## Inputs and outputs

The driver accepts any audio format supported by FFmpeg and a UTF-8 reference
transcript. It writes the hypothesis to `work/<mode>.txt` and writes a JSON
result to the path selected by `--out`. The JSON includes the source commit,
model, language, metric, score, edit count, duration, RTF, thread count, beam
width, chunk size, and streaming latency fields when applicable.

English scoring uses normalized word error rate. Chinese scoring uses character
error rate over Han characters. These metrics are not interchangeable. The
harness does not test hotword context biasing, speaker diarization, or a network
service.

## Direct harness commands

The driver builds these binaries with `cargo build --release`:

- `target/release/tinyasr-strix-halo-bench` for offline transcription.
- `target/release/stream` for streaming.

Their command-line arguments and event handling are in `src/main.rs` and
`src/bin/stream.rs`. The public model files are available from
[TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR)
and the pinned upstream repository.
