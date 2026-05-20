use bytes::Bytes;

#[derive(Debug, Clone)]
pub struct RtpPacket {
    pub version: u8,
    pub padding: bool,
    pub extension: bool,
    pub csrc_count: u8,
    pub marker: bool,
    pub payload_type: u8,
    pub sequence: u16,
    pub timestamp: u32,
    pub ssrc: u32,
    pub payload: Bytes,
}

pub fn parse_rtp(packet: Bytes) -> Option<RtpPacket> {
    if packet.len() < 12 {
        return None;
    }

    let b0 = packet[0];
    let version = (b0 & 0xC0) >> 6;
    if version != 2 {
        return None;
    }

    let padding = (b0 & 0x20) != 0;
    let extension = (b0 & 0x10) != 0;
    let csrc_count = b0 & 0x0F;

    let b1 = packet[1];
    let marker = (b1 & 0x80) != 0;
    let payload_type = b1 & 0x7F;

    let sequence = u16::from_be_bytes([packet[2], packet[3]]);
    let timestamp = u32::from_be_bytes([packet[4], packet[5], packet[6], packet[7]]);
    let ssrc = u32::from_be_bytes([packet[8], packet[9], packet[10], packet[11]]);

    let mut header_len = 12 + (csrc_count as usize * 4);
    
    // Handle RTP Extensions
    if extension {
        if packet.len() < header_len + 4 {
            return None;
        }
        let ext_len = u16::from_be_bytes([packet[header_len + 2], packet[header_len + 3]]) as usize;
        header_len += 4 + (ext_len * 4);
    }

    if packet.len() < header_len {
        return None;
    }

    // ZERO-COPY PAYLOAD EXTRACTION
    let payload = packet.slice(header_len..);

    Some(RtpPacket {
        version,
        padding,
        extension,
        csrc_count,
        marker,
        payload_type,
        sequence,
        timestamp,
        ssrc,
        payload,
    })
}
