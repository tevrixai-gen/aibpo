import { useAdminStore } from "@/stores/adminStore";
import { fmtMs } from "@/lib/formatters";

export function StatusPill() {
  const latency = useAdminStore((s) => s.metrics.avgLatency);
  const healthy = latency < 200;
  return (
    <div className="inline-flex items-center gap-2 rounded-full border border-border bg-card/60 px-3 py-1 text-xs">
      <span className="relative flex h-1.5 w-1.5">
        <span className={`absolute inset-0 animate-pulse-ring rounded-full ${healthy ? "bg-success/60" : "bg-warning/60"}`} />
        <span className={`relative h-1.5 w-1.5 rounded-full ${healthy ? "bg-success" : "bg-warning"}`} />
      </span>
      <span className="text-foreground">{healthy ? "System Healthy" : "Degraded"}</span>
      <span className="text-muted-foreground">·</span>
      <span className="font-mono text-muted-foreground">Latency {fmtMs(latency)}</span>
    </div>
  );
}