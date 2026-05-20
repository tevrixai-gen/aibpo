import { CalendarClock, CheckCircle2, XCircle } from "lucide-react";
import { useAgentStore } from "@/stores/agentStore";
import { toast } from "@/hooks/use-toast";

export function ActionBar() {
  const call = useAgentStore((s) => s.call);
  const end = useAgentStore((s) => s.end);
  const disabled = call !== "active";
  const act = (label: string) => () => { toast({ title: label, description: "Outcome logged to CRM." }); end(); };
  return (
    <div className="flex flex-wrap items-center justify-end gap-2 border-t border-border bg-card/40 px-4 py-3">
      <button onClick={act("Follow-up scheduled")} disabled={disabled} className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-1.5 text-xs font-medium hover:bg-secondary disabled:cursor-not-allowed disabled:opacity-40"><CalendarClock className="h-3.5 w-3.5" /> Schedule follow-up</button>
      <button onClick={act("Lead rejected")} disabled={disabled} className="inline-flex items-center gap-1.5 rounded-lg border border-destructive/30 bg-destructive/10 px-3 py-1.5 text-xs font-medium text-destructive hover:bg-destructive/20 disabled:cursor-not-allowed disabled:opacity-40"><XCircle className="h-3.5 w-3.5" /> Reject lead</button>
      <button onClick={act("Deal closed")} disabled={disabled} className="inline-flex items-center gap-1.5 rounded-lg bg-success px-3.5 py-1.5 text-xs font-medium text-success-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-40"><CheckCircle2 className="h-3.5 w-3.5" /> Close deal</button>
    </div>
  );
}
