use std::env;
use std::fs;
use std::time::Instant;

use tinyasr::{Models, Transcription};

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 8 {
        eprintln!("usage: {} ASR VAD LANG AUDIO_F32 THREADS BEAM OUTPUT", args[0]);
        std::process::exit(2);
    }
    let threads: usize = args[5].parse().expect("threads must be an integer");
    let beam: usize = args[6].parse().expect("beam must be an integer");
    let load_start = Instant::now();
    let mut models = Models::load_file(&args[1], &args[2]).expect("model load failed");
    let load_s = load_start.elapsed().as_secs_f64();
    models.set_threads(threads);

    let bytes = fs::read(&args[4]).expect("audio read failed");
    if bytes.len() % 4 != 0 {
        eprintln!("audio byte length is not a multiple of four");
        std::process::exit(2);
    }
    let pcm: Vec<f32> = bytes
        .chunks_exact(4)
        .map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]))
        .collect();

    let inference_start = Instant::now();
    let mut transcription = Transcription::new(&models, &args[3], beam).expect("transcription setup failed");
    transcription.push(&pcm);
    transcription.finish();
    let mut hypothesis = String::new();
    for words in &mut transcription {
        for word in words {
            if !hypothesis.is_empty() && !word.join {
                hypothesis.push(' ');
            }
            hypothesis.push_str(&word.text);
        }
    }
    let inference_s = inference_start.elapsed().as_secs_f64();
    fs::write(&args[7], hypothesis).expect("hypothesis write failed");
    println!(
        "load_s={load_s:.6} inference_s={inference_s:.6} duration_s={:.6} samples={} threads={threads} beam={beam}",
        pcm.len() as f64 / 16000.0,
        pcm.len()
    );
}
