import { useEffect, useRef } from "react";
import { Mic, MicOff, PhoneOff, Phone, Circle } from "lucide-react";
import { useAgentStore } from "@/stores/agentStore";

const statusTone = {
  ready: "bg-success/10 text-success border-success/30",
  busy: "bg-warning/10 text-warning border-warning/30",
  away: "bg-muted text-muted-foreground border-border",
};

export function Softphone() {
  const status = useAgentStore((s) => s.status);
  const setStatus = useAgentStore((s) => s.setStatus);
  const call = useAgentStore((s) => s.call);
  const muted = useAgentStore((s) => s.muted);
  const toggleMute = useAgentStore((s) => s.toggleMute);
  const end = useAgentStore((s) => s.end);
  const ringIncoming = useAgentStore((s) => s.ringIncoming);
  const remoteStream = useAgentStore((s) => s.remoteStream);

  const audioRef = useRef<HTMLAudioElement>(null);

  // Bind WebRTC stream to audio element for playback
  useEffect(() => {
    if (audioRef.current && remoteStream) {
      audioRef.current.srcObject = remoteStream;
    }
  }, [remoteStream]);

  return (
    <div className="glass sticky top-0 z-20 flex h-14 items-center justify-between border-b border-border px-4 shadow-sm">
      <div className="flex items-center gap-3">
        <div className="grid h-7 w-7 place-items-center rounded-lg shadow-inner" style={{ background: "var(--gradient-primary)" }}><span className="text-[11px] font-bold text-primary-foreground">V</span></div>
        <span className="text-sm font-semibold tracking-tight">Agent Workspace</span>
        <span className="ml-2 hidden font-mono text-[10px] uppercase tracking-wider text-muted-foreground sm:inline">ext 4082 · NOC-3</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="mr-2 flex items-center gap-1 rounded-lg border border-border bg-card p-0.5">
          {(["ready","busy","away"] as const).map((s) => (
            <button key={s} onClick={() => setStatus(s)} className={`flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs capitalize transition-all ${status === s ? statusTone[s] + " border font-medium shadow-sm" : "text-muted-foreground hover:text-foreground"}`}>
              <Circle className="h-2 w-2 fill-current" />{s}
            </button>
          ))}
        </div>
        
        {/* Hidden Audio Element for WebRTC Playback */}
        <audio ref={audioRef} autoPlay playsInline className="hidden" />

        {call !== "active" ? (
          <button onClick={ringIncoming} disabled={call !== "idle"} className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-4 py-1.5 text-xs font-medium text-primary-foreground shadow-[var(--shadow-elegant)] transition hover:shadow-primary/20 hover:-translate-y-px disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:translate-y-0 disabled:hover:shadow-none">
            <Phone className="h-3.5 w-3.5" /> Simulate incoming
          </button>
        ) : (
          <>
            <button onClick={toggleMute} className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${muted ? "border-warning/40 bg-warning/10 text-warning hover:bg-warning/20" : "border-border bg-card text-foreground hover:bg-muted"}`}>
              {muted ? <MicOff className="h-3.5 w-3.5" /> : <Mic className="h-3.5 w-3.5" />}{muted ? "Unmute" : "Mute"}
            </button>
            <button onClick={end} className="inline-flex items-center gap-1.5 rounded-lg bg-destructive px-4 py-1.5 text-xs font-medium text-destructive-foreground transition-all hover:bg-destructive/90 shadow-sm">
              <PhoneOff className="h-3.5 w-3.5" /> End call
            </button>
          </>
        )}
      </div>
    </div>
  );
}
