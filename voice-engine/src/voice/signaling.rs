use axum::{
    extract::{ws::{Message, WebSocket, WebSocketUpgrade}, State},
    response::Response,
};
use webrtc::{
    api::{media_engine::MediaEngine, APIBuilder},
    peer_connection::{
        configuration::RTCConfiguration,
        sdp::session_description::RTCSessionDescription, RTCPeerConnection,
    },
    track::track_local::{track_local_static_sample::TrackLocalStaticSample, TrackLocal},
    rtp_transceiver::rtp_codec::RTCRtpCodecCapability,
    media::Sample,
};
use std::sync::Arc;
use tokio::sync::mpsc;
use futures_util::{StreamExt, SinkExt};
use std::time::Duration;

use crate::flow::engine::Flow;
use crate::ai::pipeline::run_full_pipeline;

pub async fn ws_handler(
    ws: WebSocketUpgrade,
    State(flow): State<Arc<Flow>>,
) -> Response {
    ws.on_upgrade(move |socket| handle_socket(socket, flow))
}

async fn handle_socket(mut socket: WebSocket, flow: Arc<Flow>) {
    println!("⚡ New WebRTC Client connected via WebSocket");

    let mut m = MediaEngine::default();
    m.register_default_codecs().unwrap();
    let api = APIBuilder::new().with_media_engine(m).build();
    let config = RTCConfiguration::default();
    let pc = Arc::new(api.new_peer_connection(config).await.unwrap());

    // 1. Create Output Track (This goes BACK to the browser)
    let output_track = Arc::new(TrackLocalStaticSample::new(
        RTCRtpCodecCapability {
            mime_type: "audio/opus".to_owned(),
            ..Default::default()
        },
        "audio".to_owned(),
        "voice-engine".to_owned(),
    ));

    // Add track to PeerConnection
    pc.add_track(Arc::clone(&output_track) as Arc<dyn TrackLocal + Send + Sync>).await.unwrap();

    // 2. Create Async Channels for the AI Pipeline
    let (audio_rx_tx, audio_rx_rx) = mpsc::channel::<Vec<u8>>(500); // Browser -> Engine
    let (audio_tx_tx, mut audio_tx_rx) = mpsc::channel::<Vec<u8>>(500); // Engine -> Browser

    // 3. Spawn the core AI loop (STT -> Flow -> TTS)
    tokio::spawn(async move {
        run_full_pipeline(audio_rx_rx, audio_tx_tx, flow).await;
    });

    // 4. Background Task: Read from Pipeline (TTS) and Push to WebRTC Track
    let output_track_clone = Arc::clone(&output_track);
    tokio::spawn(async move {
        while let Some(tts_audio) = audio_tx_rx.recv().await {
            // Write audio sample to WebRTC track (browser plays it instantly)
            let sample = Sample {
                data: bytes::Bytes::from(tts_audio),
                duration: Duration::from_millis(20),
                ..Default::default()
            };
            let _ = output_track_clone.write_sample(&sample).await;
        }
    });

    // 5. Handle Incoming Audio from Browser
    pc.on_track(Box::new(move |track, _receiver, _transceiver| {
        println!("🎤 Incoming Audio Track active!");
        let audio_rx_tx = audio_rx_tx.clone();
        
        Box::pin(async move {
            let mut buf = vec![0u8; 1500];
            while let Ok((n, _)) = track.read(&mut buf).await {
                // Instantly push raw audio chunks to STT engine channel
                let _ = audio_rx_tx.send(buf[..n].to_vec()).await;
            }
        })
    }));

    // 6. Complete WebSocket Signaling
    while let Some(msg) = socket.recv().await {
        if let Ok(Message::Text(text)) = msg {
            let offer: RTCSessionDescription = serde_json::from_str(&text).unwrap();
            pc.set_remote_description(offer).await.unwrap();
            let answer = pc.create_answer(None).await.unwrap();
            pc.set_local_description(answer.clone()).await.unwrap();
            socket.send(Message::Text(serde_json::to_string(&answer).unwrap())).await.unwrap();
        }
    }
}
