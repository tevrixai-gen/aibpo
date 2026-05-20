FROM rust:1.75 AS builder

WORKDIR /app
COPY Cargo.toml Cargo.lock* ./
COPY src ./src

# Build for release (optimized)
RUN cargo build --release

# Distroless or slim image for ultra-fast boot times
FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y libssl-dev && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=builder /app/target/release/voice-engine /app/voice-engine

# Expose WebRTC Signaling, RTP UDP, and Metrics
EXPOSE 3000
EXPOSE 5060/udp
EXPOSE 9100

CMD ["./voice-engine"]
