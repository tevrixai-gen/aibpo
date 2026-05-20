const connectBtn = document.getElementById('connectBtn');
const statusText = document.getElementById('status');
const remoteAudio = document.getElementById('remoteAudio');

let pc;
let ws;

connectBtn.addEventListener('click', async () => {
    connectBtn.disabled = true;
    statusText.textContent = "Requesting Microphone...";

    try {
        // 1. Get ultra-low latency microphone stream
        const stream = await navigator.mediaDevices.getUserMedia({ 
            audio: { 
                echoCancellation: true, 
                noiseSuppression: true, 
                latency: 0.01 // Demand lowest latency 
            } 
        });

        statusText.textContent = "Connecting to Engine...";
        
        // 2. Initialize WebRTC Peer Connection
        pc = new RTCPeerConnection({
            iceServers: [{ urls: 'stun:stun.l.google.com:19302' }]
        });

        // 3. Add local microphone to WebRTC
        stream.getTracks().forEach(track => pc.addTrack(track, stream));

        // 4. Handle incoming AI voice
        pc.ontrack = (event) => {
            console.log("🔊 Incoming Audio Track!");
            remoteAudio.srcObject = event.streams[0];
        };

        // 5. Connect WebSocket Signaling to Rust Engine
        ws = new WebSocket('ws://localhost:3000/signaling');

        ws.onopen = async () => {
            console.log("⚡ Signaling connected");
            // Create Offer
            const offer = await pc.createOffer();
            await pc.setLocalDescription(offer);
            
            // Send SDP Offer to Rust
            ws.send(JSON.stringify(pc.localDescription));
        };

        ws.onmessage = async (event) => {
            // Receive SDP Answer from Rust
            const answer = JSON.parse(event.data);
            await pc.setRemoteDescription(answer);
            
            statusText.textContent = "Connected ⚡ Streaming Live";
            statusText.className = "status connected";
        };

        ws.onerror = (err) => {
            console.error("Signaling Error:", err);
            statusText.textContent = "Connection Error";
            connectBtn.disabled = false;
        };

    } catch (err) {
        console.error("Microphone access denied or error:", err);
        statusText.textContent = "Microphone Error";
        connectBtn.disabled = false;
    }
});
