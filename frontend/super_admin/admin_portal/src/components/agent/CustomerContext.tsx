import { useAgentStore } from "@/stores/agentStore";
import { Mail, Phone } from "lucide-react";

export function CustomerContext() {
  const c = useAgentStore((s) => s.customer);
  if (!c) return (<div className="grid h-full place-items-center rounded-xl border border-dashed border-border bg-card/40 p-6 text-center text-sm text-muted-foreground">Customer context appears here when a call is active.</div>);
  const intentTone: Record<string, string> = {
    primary: "bg-primary/10 text-primary border-primary/20",
    accent: "bg-accent/10 text-accent border-accent/20",
    success: "bg-success/10 text-success border-success/20",
    warning: "bg-warning/10 text-warning border-warning/20",
  };
  return (
    <div className="flex h-full min-h-0 flex-col rounded-xl border border-border bg-card">
      <div className="border-b border-border p-5">
        <div className="flex items-center gap-3">
          <div className="grid h-12 w-12 place-items-center rounded-full text-lg font-semibold text-primary-foreground" style={{ background: "var(--gradient-primary)" }}>{c.name.split(" ").map((n) => n[0]).join("")}</div>
          <div className="min-w-0">
            <div className="truncate text-base font-semibold">{c.name}</div>
            <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1"><Phone className="h-3 w-3" /> {c.phone}</span>
              <span className="inline-flex items-center gap-1"><Mail className="h-3 w-3" /> {c.email}</span>
            </div>
          </div>
        </div>
        <div className="mt-4 flex items-center justify-between gap-2">
          <span className={`rounded-md border px-2 py-1 text-xs ${intentTone[c.intent.color]}`}>Intent · {c.intent.label}</span>
          <div className="text-right">
            <div className="text-[10px] uppercase tracking-wider text-muted-foreground">Lead score</div>
            <div className="text-lg font-semibold tabular-nums text-success">{c.leadScore}</div>
          </div>
        </div>
      </div>
      <div className="flex-1 overflow-auto p-5 scrollbar-thin">
        <div className="mb-2 text-xs font-medium uppercase tracking-wider text-muted-foreground">Recent CRM activity</div>
        <ul className="space-y-3">
          {c.history.map((h, i) => (
            <li key={i} className="flex gap-3 rounded-lg border border-border bg-background/40 p-3">
              <div className="mt-1 h-2 w-2 shrink-0 rounded-full bg-primary" />
              <div className="min-w-0 text-sm"><div className="truncate">{h.note}</div><div className="text-xs text-muted-foreground">{h.date}</div></div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
