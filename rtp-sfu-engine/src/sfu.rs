use bytes::Bytes;
use dashmap::DashMap;
use std::net::SocketAddr;
use std::sync::Arc;
use tokio::net::UdpSocket;

pub struct SfuEngine {
    // room_id -> list of participants
    pub rooms: DashMap<String, Vec<SocketAddr>>,
    socket: Arc<UdpSocket>,
}

impl SfuEngine {
    pub fn new(socket: Arc<UdpSocket>) -> Self {
        Self {
            rooms: DashMap::new(),
            socket,
        }
    }

    pub fn add_participant(&self, room: &str, addr: SocketAddr) {
        let mut peers = self.rooms.entry(room.to_string()).or_insert_with(Vec::new);
        if !peers.contains(&addr) {
            peers.push(addr);
        }
    }

    /// Forwards an audio frame to all participants in a room EXCEPT the sender
    pub async fn forward(&self, room: &str, data: &Bytes, sender: SocketAddr) {
        if let Some(peers) = self.rooms.get(room) {
            for addr in peers.iter() {
                if *addr != sender {
                    let _ = self.socket.send_to(data, addr).await;
                }
            }
        }
    }
}
