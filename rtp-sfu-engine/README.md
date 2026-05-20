# RTP SFU Engine (Rust)

This is a **custom media engine core** written in Rust. It serves as a highly optimized replacement for generic media servers (like FreeSWITCH or standard LiveKit edges) when striving for **sub-300ms ultra-low latency** in AI Voice deployments.

## Why this exists?
Standard VoIP infrastructure parses SIP, establishes SDP, and then shuffles RTP packets through huge state machines. When building real-time AI (like a FAANG-level BPO agent), you only care about three things:
1. Getting the audio from the network as fast as possible.
2. Filtering out silence to save LLM/STT costs.
3. Handing raw PCM frames to the AI pipeline instantly.

This Rust engine strips out all the fat and uses a zero-copy (`bytes::BytesMut`), lock-free (`dashmap`), asynchronous (`tokio`) approach.

## Features
* **Zero-copy RTP Parsing:** Extracts payload directly from the UDP buffer socket using `Bytes`.
* **Jitter Buffer:** BTreeMap-backed sorting to handle out-of-order UDP packets naturally.
* **Opus Codec Integration:** Native Opus decoding/encoding via `audiopus`.
* **VAD (Voice Activity Detection):** Integrates WebRTC VAD to aggressively drop silent frames at the media layer before they ever hit your Python STT workers.
* **Minimal SFU:** Lock-free participant forwarding for multi-agent or supervisor injection.

## Prerequisites (Linux/macOS)
You need `libopus` installed on your system for the `audiopus` crate to compile.

**Ubuntu/Debian:**
```bash
sudo apt-get install libopus-dev
```

**macOS:**
```bash
brew install opus
```

## Running
```bash
cargo build --release
./target/release/rtp-sfu-engine
```

## Next Level Optimizations (TODO)
- **`io_uring` / `epoll`:** Swap standard `tokio` sockets for `tokio-uring` to bypass standard kernel overhead.
- **SIMD Audio:** Apply SIMD instructions to PCM audio arrays if performing local noise suppression (RNNoise).
- **Packet Loss Concealment (PLC):** If the Jitter buffer detects missing sequence numbers, inject synthetic comfort noise or PLC frames to keep the STT engine from hallucinating.
