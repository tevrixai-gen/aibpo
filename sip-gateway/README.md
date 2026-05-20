# SIP Gateway Setup (Kamailio)

To receive PSTN (normal phone calls) from Exotel, Twilio, or any SIP provider, you must run Kamailio. Kamailio handles the heavy SIP signaling overhead, and extracts the raw `RTP` (Real-Time Protocol) packets, sending them directly to your Rust engine for 0-latency processing.

## Installation (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install kamailio kamailio-rtp-modules rtpproxy
```

## Running RTP Proxy (The Bridge)
RTP Proxy acts as the bridge for audio packets.

```bash
# Run rtpproxy on port 7722 for Kamailio control
rtpproxy -l 0.0.0.0 -s udp:127.0.0.1:7722
```

## Running Kamailio
Copy the `kamailio.cfg` from this directory into `/etc/kamailio/kamailio.cfg` and start the service.

```bash
sudo cp kamailio.cfg /etc/kamailio/kamailio.cfg
sudo systemctl restart kamailio
```

## Architecture
1. User dials `+1 800 123 4567` (Exotel)
2. Exotel sends SIP `INVITE` to Kamailio (`Port 5060`)
3. Kamailio intercepts and sets up the audio bridge.
4. Raw Audio flows to Rust Engine `UDP Port 5060` (as defined in `src/main.rs`).
