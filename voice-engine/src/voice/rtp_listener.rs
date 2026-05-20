use tokio::net::UdpSocket;
use std::sync::Arc;
use tokio::sync::mpsc;
use crate::flow::engine::Flow;
use crate::ai::pipeline::run_full_pipeline;

/// Listens for raw RTP packets coming from Kamailio SIP Gateway
pub async fn start_rtp_listener(port: u16, flow: Arc<Flow>) {
    let bind_addr = format!("0.0.0.0:{}", port);
    let socket = Arc::new(UdpSocket::bind(&bind_addr).await.unwrap());
    println!("📞 Raw RTP listener bound on udp://{}", bind_addr);

    // Channels for Pipeline
    let (audio_rx_tx, audio_rx_rx) = mpsc::channel::<Vec<u8>>(500);
    let (audio_tx_tx, mut audio_tx_rx) = mpsc::channel::<Vec<u8>>(500);

    // Spawn AI Pipeline
    tokio::spawn(async move {
        run_full_pipeline(audio_rx_rx, audio_tx_tx, flow).await;
    });

    // Task to send TTS RTP back to Kamailio 
    // (Requires proper RTP Header construction in production)
    // let socket_send = Arc::clone(&socket);
    tokio::spawn(async move {
        while let Some(_audio_out) = audio_tx_rx.recv().await {
            // socket_send.send_to(&audio_out, "127.0.0.1:7722").await;
        }
    });

    let mut buf = [0u8; 1500]; // Max MTU Size

    loop {
        match socket.recv_from(&mut buf).await {
            Ok((len, _src)) => {
                // 12-byte RTP header, payload starts after
                if len > 12 {
                    let payload = &buf[12..len];
                    // Stream to STT Engine
                    let _ = audio_rx_tx.send(payload.to_vec()).await;
                }
            }
            Err(e) => {
                eprintln!("RTP Receive Error: {}", e);
            }
        }
    }
}
