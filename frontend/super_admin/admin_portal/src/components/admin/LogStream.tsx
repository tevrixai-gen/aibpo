import { memo, useEffect, useRef } from "react";
import { Pause, Play, Trash2 } from "lucide-react";
import { useAdminStore } from "@/stores/adminStore";
import { fmtTime } from "@/lib/formatters";

const colors: Record<string, string> = {
  CALL_CONNECTED: "text-success",
  AI_RESPONSE_SENT: "text-primary",
  INTENT_DETECTED: "text-accent",
  CRM_UPDATED: "text-warning",
  TRANSFER_REQUESTED: "text-warning",
  CALL_ENDED: "text-muted-foreground",
  BILLING_LOGGED: "text-primary",
  SIP_HANDSHAKE_OK: "text-success",
  WORKER_HEARTBEAT: "text-muted-foreground",
  RECORDING_UPLOADED: "text-accent",
};

function LogStreamImpl() {
  const events = useAdminStore((s) => s.events);
  const paused = useAdminStore((s) => s.paused);
  const setPaused = useAdminStore((s) => s.setPaused);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!paused && ref.current) ref.current.scrollTop = 0;
  }, [events, paused]);

  return (
    <div className="flex h-full flex-col rounded-xl border border-border bg-card">
      <div className="flex items-center justify-between border-b border-border px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-success" />
          <span className="text-sm font-medium">Live event stream</span>
          <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{events.length} events</span>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => setPaused(!paused)}
            className="grid h-7 w-7 place-items-center rounded-md text-muted-foreground hover:bg-secondary hover:text-foreground"
            title={paused ? "Resume" : "Pause"}
          >
            {paused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
          </button>
          <button
            onClick={() => useAdminStore.setState({ events: [] })}
            className="grid h-7 w-7 place-items-center rounded-md text-muted-foreground hover:bg-secondary hover:text-foreground"
            title="Clear"
          >
            <Trash2 className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>
      <div ref={ref} className="scrollbar-thin h-72 overflow-auto px-4 py-2 font-mono text-xs leading-relaxed">
        {events.length === 0 && <div className="py-8 text-center text-muted-foreground">Waiting for events…</div>}
        {events.map((e, i) => (
          <div key={`${e.ts}-${i}`} className="flex gap-3 py-0.5">
            <span className="text-muted-foreground">{fmtTime(e.ts)}</span>
            <span className={colors[e.type] ?? "text-foreground"}>{e.type}</span>
            <span className="truncate text-muted-foreground">{e.msg.slice(e.type.length + 1)}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export const LogStream = memo(LogStreamImpl);