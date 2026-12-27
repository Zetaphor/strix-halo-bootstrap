use std::env;
use std::fs;
use std::thread;
use std::time::{Duration, Instant};

use tinyasr::{Event, Models, Options, Session, Word};

#[derive(Default)]
struct Counters {
    partial: usize,
    nonempty_partial: usize,
    commits: usize,
    eous: usize,
}

fn has_text(words: &[Word]) -> bool {
    words.iter().any(|word| word.text.chars().any(|c| {
        c.is_numeric() || c.is_ascii_uppercase() || c.is_ascii_lowercase()
            || (!c.is_ascii() && !c.is_whitespace() && !c.is_ascii_punctuation())
    }))
}

fn handle_events(events: Vec<Event>, committed: &mut Vec<Word>, counters: &mut Counters) -> bool {
    let mut nonempty_partial = false;
    for event in events {
        match event {
            Event::Commit(words) => {
                counters.commits += 1;
                committed.extend(words);
            }
            Event::Replace(words) => {
                *committed = words;
            }
            Event::Partial { open, tail } => {
                counters.partial += 1;
                if has_text(&open) || has_text(&tail) {
                    counters.nonempty_partial += 1;
                    nonempty_partial = true;
                }
            }
            Event::Eou { .. } => counters.eous += 1,
        }
    }
    nonempty_partial
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 9 {
        eprintln!("usage: {} ASR VAD LANG AUDIO_F32 THREADS BEAM OUTPUT MODE", args[0]);
        std::process::exit(2);
    }
    let threads: usize = args[5].parse().expect("threads must be an integer");
    let beam: usize = args[6].parse().expect("beam must be an integer");
    let mode = args[8].as_str();
    if mode != "fast" && mode != "realtime" {
        eprintln!("mode must be fast or realtime");
        std::process::exit(2);
    }

    let load_start = Instant::now();
    let mut models = Models::load_file(&args[1], &args[2]).expect("model load failed");
    let load_s = load_start.elapsed().as_secs_f64();
    models.set_threads(threads);
    let chunk_ms = models.chunk_ms().max(1);
    let chunk_samples = chunk_ms as usize * 16;

    let bytes = fs::read(&args[4]).expect("audio read failed");
    if bytes.len() % 4 != 0 {
        eprintln!("audio byte length is not a multiple of four");
        std::process::exit(2);
    }
    let pcm: Vec<f32> = bytes
        .chunks_exact(4)
        .map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]))
        .collect();
    let duration_s = pcm.len() as f64 / 16000.0;

    let options = Options { clock: None, decode_rtf: 0.1, beam, low_cpu: false };
    let mut session = Session::new(&models, &args[3], options).expect("streaming setup failed");
    let start = Instant::now();
    let mut committed: Vec<Word> = Vec::new();
    let mut counters = Counters::default();
    let mut fed_samples = 0usize;
    let mut chunks = 0usize;
    let mut push_s = 0.0f64;
    let mut first_partial_audio_s = -1.0f64;
    let mut first_partial_wall_s = -1.0f64;
    let mut first_partial_lag_s = -1.0f64;
    let mut max_lag_s = -1.0f64;

    for chunk in pcm.chunks(chunk_samples) {
        fed_samples += chunk.len();
        chunks += 1;
        let audio_s = fed_samples as f64 / 16000.0;
        if mode == "realtime" {
            let target = start + Duration::from_secs_f64(audio_s);
            let now = Instant::now();
            if now < target {
                thread::sleep(target - now);
            }
        }
        let push_start = Instant::now();
        let events = session.push(chunk);
        let saw_partial = handle_events(events, &mut committed, &mut counters);
        push_s += push_start.elapsed().as_secs_f64();
        let wall_s = start.elapsed().as_secs_f64();
        let lag_s = wall_s - audio_s;
        max_lag_s = max_lag_s.max(lag_s);
        if saw_partial && first_partial_audio_s < 0.0 {
            first_partial_audio_s = audio_s;
            first_partial_wall_s = wall_s;
            first_partial_lag_s = lag_s;
        }
    }

    let finish_start = Instant::now();
    let events = session.finish();
    let saw_partial = handle_events(events, &mut committed, &mut counters);
    let finish_s = finish_start.elapsed().as_secs_f64();
    let wall_s = start.elapsed().as_secs_f64();
    if saw_partial && first_partial_audio_s < 0.0 {
        first_partial_audio_s = duration_s;
        first_partial_wall_s = wall_s;
        first_partial_lag_s = wall_s - duration_s;
    }

    let mut hypothesis = String::new();
    for word in &committed {
        if !hypothesis.is_empty() && !word.join {
            hypothesis.push(' ');
        }
        hypothesis.push_str(&word.text);
    }
    fs::write(&args[7], hypothesis).expect("hypothesis write failed");
    let inference_s = push_s + finish_s;
    println!(
        "load_s={load_s:.6} inference_s={inference_s:.6} wall_s={wall_s:.6} duration_s={duration_s:.6} samples={} threads={threads} beam={beam} chunk_ms={chunk_ms} chunks={chunks} push_s={push_s:.6} finish_s={finish_s:.6} partial_events={} nonempty_partial_events={} commit_events={} eou_events={} first_partial_audio_s={first_partial_audio_s:.6} first_partial_wall_s={first_partial_wall_s:.6} first_partial_lag_s={first_partial_lag_s:.6} max_lag_s={max_lag_s:.6} final_lag_s={:.6}",
        pcm.len(), counters.partial, counters.nonempty_partial, counters.commits, counters.eous, wall_s - duration_s
    );
}
