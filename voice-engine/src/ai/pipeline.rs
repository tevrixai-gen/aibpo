use tokio::sync::mpsc::{Receiver, Sender};
use std::sync::Arc;
use crate::flow::engine::Flow;
use super::stt::SttEngine;
use super::tts::TtsEngine;

/// The Core Hot-Path Pipeline 
/// [Audio IN] -> STT -> Logic -> TTS -> [Audio OUT]
pub async fn run_full_pipeline(
    mut audio_rx: Receiver<Vec<u8>>,
    audio_tx: Sender<Vec<u8>>,
    flow_engine: Arc<Flow>,
) {
    let mut stt = SttEngine::new();
    let tts = TtsEngine::new();

    println!("⚡ AI Pipeline Initialized. Waiting for audio stream...");

    while let Some(chunk) = audio_rx.recv().await {
        // 1. Stream Chunk into STT Engine
        if let Some(transcription) = stt.process_chunk(&chunk).await {
            println!("🗣️ [User Said]: {}", transcription);

            // 2. Ultra-Fast Intent Matching (Mocked: 1 = Loan Intent)
            let intent_id = if transcription.to_lowercase().contains("loan") { 1 } else { 0 };

            // 3. Flow Engine Decision (< 0.1ms)
            let response = flow_engine.run(&[intent_id], &transcription);
            
            if !response.is_empty() {
                println!("🧠 [AI Decision]: {}", response);

                // 4. TTS Synthesis Pipeline
                let tts_audio = tts.synthesize(&response).await;

                // 5. Stream back to WebRTC Output Track or Kamailio RTP
                if audio_tx.send(tts_audio).await.is_err() {
                    eprintln!("Pipeline output channel closed.");
                    break;
                }
            }
        }
    }
}
