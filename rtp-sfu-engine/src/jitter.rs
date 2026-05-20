use bytes::Bytes;
use std::collections::BTreeMap;

pub struct JitterBuffer {
    buffer: BTreeMap<u16, Bytes>,
    expected: u16,
    initialized: bool,
}

impl JitterBuffer {
    pub fn new() -> Self {
        Self {
            buffer: BTreeMap::new(),
            expected: 0,
            initialized: false,
        }
    }

    pub fn insert(&mut self, seq: u16, data: Bytes) {
        if !self.initialized {
            self.expected = seq;
            self.initialized = true;
        }

        // Handle sequence number wrap-around (simplified sliding window logic)
        if seq.wrapping_sub(self.expected) < 32768 {
            self.buffer.insert(seq, data);
        }
    }

    pub fn next_frame(&mut self) -> Option<Bytes> {
        if !self.initialized {
            return None;
        }

        if let Some(frame) = self.buffer.remove(&self.expected) {
            self.expected = self.expected.wrapping_add(1);
            Some(frame)
        } else {
            // Drop frames and resync if buffer grows too large (prevent memory leak)
            if self.buffer.len() > 50 {
                if let Some((&first_seq, _)) = self.buffer.iter().next() {
                    self.expected = first_seq;
                }
            }
            // In a production system, implement Packet Loss Concealment (PLC) here
            None
        }
    }
}
