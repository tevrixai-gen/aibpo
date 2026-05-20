//! Speech-to-Text Module (Vosk / Whisper.cpp Wrapper)

pub struct SttEngine {
    buffer: Vec<u8>
}

impl SttEngine {
    pub fn new() -> Self {
        Self { buffer: Vec::new() }
    }

    /// Feeds incoming audio bytes into the STT model.
    /// Returns `Some(text)` when a complete phrase is transcribed.
    pub async fn process_chunk(&mut self, chunk: &[u8]) -> Option<String> {
        self.buffer.extend_from_slice(chunk);

        // MOCK SIMULATION:
        // In production, you would stream this buffer into Vosk or Whisper.cpp
        // For this demo, when we receive ~2 seconds of audio data, we trigger a fake transcript.
        if self.buffer.len() > 64000 {
            self.buffer.clear();
            return Some("I need help with my loan".to_string());
        }
        None
    }
}
