use anyhow::Result;
use audiopus::{coder::Decoder, coder::Encoder, Application, Channels, SampleRate};
use bytes::Bytes;
use webrtc_vad::{Vad, VadMode};

pub struct AudioProcessor {
    decoder: Decoder,
    encoder: Encoder,
    vad: Vad,
}

impl AudioProcessor {
    pub fn new() -> Result<Self> {
        // Typically phone audio is 8kHz Mono. Adjust to 16kHz/48kHz if using WebRTC Native.
        let decoder = Decoder::new(SampleRate::Hz8000, Channels::Mono)?;
        let encoder = Encoder::new(SampleRate::Hz8000, Channels::Mono, Application::Voip)?;
        
        let mut vad = Vad::new();
        vad.set_mode(VadMode::Aggressive); // Aggressive silence removal

        Ok(Self {
            decoder,
            encoder,
            vad,
        })
    }

    /// Decodes Opus, checks VAD. If speech, encodes back to Opus (or passes PCM to AI).
    pub fn process_opus_frame(&mut self, opus_payload: &[u8]) -> Result<Option<Bytes>> {
        // 1. Decode Opus to 16-bit PCM
        let mut pcm = vec![0i16; 320]; // Buffer for 20ms at 8kHz
        let decoded_len = self.decoder.decode(Some(opus_payload), &mut pcm, false)?;

        // 2. WebRTC VAD Check
        // Cast i16 slice to u8 slice safely for VAD logic
        let pcm_bytes =
            unsafe { std::slice::from_raw_parts(pcm.as_ptr() as *const u8, decoded_len * 2) };
            
        let is_speech = self.vad.is_voice_segment(pcm_bytes)?;

        if !is_speech {
            // Drop silent frames to save STT API costs and latency
            return Ok(None);
        }

        // --- At this point in a real pipeline, you send `pcm` to your WS-STT Engine ---

        // 3. Re-encode to Opus (if forwarding via SFU)
        let mut out_opus = vec![0u8; 128];
        let enc_len = self.encoder.encode(&pcm[..decoded_len], &mut out_opus)?;
        out_opus.truncate(enc_len);

        Ok(Some(Bytes::from(out_opus)))
    }
}
