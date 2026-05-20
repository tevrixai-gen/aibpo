import { create } from "zustand";
import { callerNames, intents, seedTranscript } from "@/mocks/data";

export type Msg = { id: string; who: "ai" | "customer" | "agent"; text: string; ts: number };
export type Status = "ready" | "busy" | "away";
export type CallState = "idle" | "incoming" | "active" | "ended";

export type Customer = {
  name: string;
  phone: string;
  email: string;
  intent: { label: string; color: string };
  leadScore: number;
  history: { date: string; note: string }[];
};

type AgentState = {
  status: Status;
  call: CallState;
  muted: boolean;
  customer: Customer | null;
  transcript: Msg[];
  remoteStream: MediaStream | null;
  pc: RTCPeerConnection | null;
  ws: WebSocket | null;
  setStatus: (s: Status) => void;
  ringIncoming: () => void;
  accept: () => Promise<void>;
  reject: () => void;
  end: () => void;
  toggleMute: () => void;
  pushAgentMsg: (text: string) => void;
};

function randomCustomer(): Customer {
  const name = callerNames[Math.floor(Math.random() * callerNames.length)];
  const intent = intents[Math.floor(Math.random() * intents.length)];
  return {
    name,
    phone: `+91 ${Math.floor(70000 + Math.random() * 9999)} ${Math.floor(10000 + Math.random() * 89999)}`,
    email: `${name.toLowerCase().replace(" ", ".")}@gmail.com`,
    intent,
    leadScore: Math.floor(55 + Math.random() * 45),
    history: [
      { date: "2 days ago", note: "Visited pricing page" },
      { date: "5 days ago", note: "Downloaded brochure" },
      { date: "2 weeks ago", note: "Inbound call (resolved)" },
    ],
  };
}

let streamTimer: ReturnType<typeof setInterval> | null = null;

export const useAgentStore = create<AgentState>((set, get) => ({
  status: "ready",
  call: "idle",
  muted: false,
  customer: null,
  transcript: [],
  remoteStream: null,
  pc: null,
  ws: null,
  
  setStatus: (s) => set({ status: s }),
  
  ringIncoming: () => {
    if (get().call !== "idle") return;
    set({ call: "incoming", customer: randomCustomer(), transcript: [] });
  },
  
  accept: async () => {
    set({ call: "active" });

    // --- FAANG-Level WebRTC Initialization ---
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
          audio: { echoCancellation: true, noiseSuppression: true, latency: 0.01 } 
      });

      const pc = new RTCPeerConnection({ iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] });
      stream.getTracks().forEach(track => pc.addTrack(track, stream));

      pc.ontrack = (event) => {
          console.log("🔊 Incoming Audio Track!");
          set({ remoteStream: event.streams[0] });
      };

      const ws = new WebSocket('ws://localhost:3000/signaling');
      
      ws.onopen = async () => {
          console.log("⚡ Signaling connected");
          const offer = await pc.createOffer();
          await pc.setLocalDescription(offer);
          ws.send(JSON.stringify(pc.localDescription));
      };

      ws.onmessage = async (event) => {
          const answer = JSON.parse(event.data);
          await pc.setRemoteDescription(answer);
          console.log("⚡ WebRTC Stream Established");
      };

      set({ pc, ws });

    } catch (err) {
      console.error("Microphone access denied or signaling failed:", err);
    }

    // Mock Transcript Flow
    let i = 0;
    if (streamTimer) clearInterval(streamTimer);
    streamTimer = setInterval(() => {
      const s = get();
      if (s.call !== "active") return;
      if (i >= seedTranscript.length) {
        clearInterval(streamTimer!);
        return;
      }
      const m = seedTranscript[i++];
      set({ transcript: [...s.transcript, { id: `m_${Date.now()}_${i}`, who: m.who as Msg["who"], text: m.text, ts: Date.now() }] });
    }, 1800);
  },
  
  reject: () => set({ call: "idle", customer: null, transcript: [] }),
  
  end: () => {
    const { pc, ws } = get();
    if (pc) pc.close();
    if (ws) ws.close();
    if (streamTimer) clearInterval(streamTimer);
    
    set({ call: "ended", remoteStream: null, pc: null, ws: null });
    setTimeout(() => set({ call: "idle", customer: null, transcript: [], muted: false }), 1500);
  },
  
  toggleMute: () => {
    const { pc, muted } = get();
    if (pc) {
      pc.getSenders().forEach((sender) => {
        if (sender.track?.kind === "audio") sender.track.enabled = muted; // Toggle enabled logic
      });
    }
    set({ muted: !muted });
  },
  
  pushAgentMsg: (text) =>
    set({
      transcript: [
        ...get().transcript,
        { id: `m_${Date.now()}`, who: "agent", text, ts: Date.now() },
      ],
    }),
}));