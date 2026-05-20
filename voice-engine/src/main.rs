use axum::{routing::get, Router};
use std::net::SocketAddr;
use std::sync::Arc;
use tokio::net::TcpListener;

mod flow;
mod voice;
mod ai; // New AI Module (STT/TTS/Pipeline)

#[tokio::main]
async fn main() {
    println!("🚀 Starting Ultra-Low Latency Voice Engine...");

    // Precompile flow into memory. No DB hits during the call.
    let global_flow = Arc::new(flow::engine::Flow {
        ops: vec![0, 2, 0],
        next: vec![1, 0, 0],
        text: vec!["Hello, how can I help?", "", "Here is your loan information."],
    });

    // 1. Start RTP Listener for SIP/Exotel
    let rtp_flow = global_flow.clone();
    tokio::spawn(async move {
        voice::rtp_listener::start_rtp_listener(5060, rtp_flow).await;
    });

    // 2. Setup WebRTC Signaling for Browser/App
    let webrtc_flow = global_flow.clone();
    let app = Router::new()
        .route("/health", get(|| async { "Engine Running Fast ⚡" }))
        .route("/signaling", get(voice::signaling::ws_handler))
        .with_state(webrtc_flow); // Inject the flow engine state into Axum

    let addr = SocketAddr::from(([0, 0, 0, 0], 3000));
    println!("🌐 Signaling server listening on {}", addr);
    
    let listener = TcpListener::bind(&addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
