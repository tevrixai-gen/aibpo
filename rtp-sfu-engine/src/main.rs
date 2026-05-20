use bytes::BytesMut;
use std::sync::Arc;
use tokio::net::UdpSocket;
use tracing::{error, info, Level};

mod audio;
mod jitter;
mod rtp;
mod sfu;
mod worker;

use jitter::JitterBuffer;
use rtp::parse_rtp;
use sfu::SfuEngine;
use worker::AiWorker;

#[tokio::main(flavor = "multi_thread", worker_threads = 8)]
async fn main() -> anyhow::Result<()> {
    // 1. Initialize tracing/logging
    tracing_subscriber::fmt()
        .with_max_level(Level::INFO)
        .init();

    // 2. Bind core UDP Socket for RTP media
    // Note: In production Linux, enable SO_REUSEPORT and spawn multiple listeners
    let socket = Arc::new(UdpSocket::bind("0.0.0.0:5004").await?);
    info!("🚀 Core RTP SFU Engine listening on 0.0.0.0:5004");

    let sfu = Arc::new(SfuEngine::new(socket.clone()));
    let mut jitter = JitterBuffer::new();

    // Pre-allocate buffer for UDP reads (Zero-copy optimization)
    let mut buf = BytesMut::with_capacity(2048);

    // 3. Audio processor (Opus decoding + WebRTC VAD)
    let mut audio_proc = audio::AudioProcessor::new().unwrap_or_else(|e| {
        error!("Failed to init audio processor. Make sure libopus is installed: {}", e);
        std::process::exit(1);
    });

    info!("⚡ VAD & Opus Codec loaded. Ready for streams.");

    loop {
        // Ensure buffer is exactly 2048 bytes
        buf.resize(2048, 0);

        match socket.recv_from(&mut buf).await {
            Ok((len, addr)) => {
                // Split off the exact packet size. `Bytes` handles ref-counting.
                let packet_bytes = buf.split_to(len).freeze();

                if let Some(pkt) = parse_rtp(packet_bytes) {
                    // Step A: Jitter Buffer (Handle out of order UDP)
                    jitter.insert(pkt.sequence, pkt.payload);

                    // Step B: Pull ordered frames
                    while let Some(frame) = jitter.next_frame() {
                        // Step C: VAD and Opus process
                        match audio_proc.process_opus_frame(&frame) {
                            Ok(Some(active_frame)) => {
                                // Step D: AI Pipeline Hook (Async)
                                let processed = AiWorker::process_audio(active_frame).await;

                                // Step E: Forward to room via SFU
                                sfu.add_participant("room-1", addr);
                                sfu.forward("room-1", &processed, addr).await;
                            }
                            Ok(None) => {
                                // Dropped by VAD (Silence) - saves massive STT costs
                            }
                            Err(e) => error!("Audio processing error: {}", e),
                        }
                    }
                }
            }
            Err(e) => {
                error!("Socket recv error: {}", e);
            }
        }
    }
}
