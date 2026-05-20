import { useEffect, useRef } from "react";
import { motion } from "framer-motion";
import { useAgentStore } from "@/stores/agentStore";
import { fmtTime } from "@/lib/formatters";
import { Bot, User, Headphones } from "lucide-react";

const tone = {
  ai: { row: "justify-start", bubble: "bg-card border-border", icon: <Bot className="h-3.5 w-3.5" />, label: "Voxis AI", color: "text-primary" },
  customer: { row: "justify-end", bubble: "bg-primary/10 border-primary/20", icon: <User className="h-3.5 w-3.5" />, label: "Customer", color: "text-foreground" },
  agent: { row: "justify-end", bubble: "bg-accent/15 border-accent/30", icon: <Headphones className="h-3.5 w-3.5" />, label: "You", color: "text-accent" },
};

export function Transcript() {
  const transcript = useAgentStore((s) => s.transcript);
  const call = useAgentStore((s) => s.call);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => { if (ref.current) ref.current.scrollTop = ref.current.scrollHeight; }, [transcript]);
  return (
    <div className="flex h-full min-h-0 flex-col rounded-xl border border-border bg-card">
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div className="flex items-center gap-2">
          <span className={`h-1.5 w-1.5 rounded-full ${call === "active" ? "animate-pulse bg-success" : "bg-muted-foreground"}`} />
          <span className="text-sm font-medium">Live transcript</span>
        </div>
        <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{transcript.length} turns</span>
      </div>
      <div ref={ref} className="scrollbar-thin flex-1 space-y-3 overflow-auto p-4">
        {transcript.length === 0 && (<div className="grid h-full place-items-center text-sm text-muted-foreground">{call === "active" ? "Listening…" : "Awaiting call"}</div>)}
        {transcript.map((m) => {
          const t = tone[m.who];
          return (
            <motion.div key={m.id} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className={`flex ${t.row}`}>
              <div className={`max-w-[75%] rounded-2xl border ${t.bubble} px-3.5 py-2`}>
                <div className={`mb-1 flex items-center gap-1.5 text-[10px] uppercase tracking-wider ${t.color}`}>{t.icon} {t.label}<span className="ml-1 font-mono text-muted-foreground/80">{fmtTime(m.ts)}</span></div>
                <div className="text-sm leading-relaxed">{m.text}</div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
