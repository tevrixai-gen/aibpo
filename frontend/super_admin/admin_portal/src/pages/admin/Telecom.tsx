import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis, CartesianGrid } from "recharts";
import { fmtNum, fmtPct } from "@/lib/formatters";
import { Zap, Loader2 } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";

const fetchTelecomProviders = async () => {
  try {
    const res = await api.get("/api/v1/admin/telecom/providers");
    return res.data;
  } catch (error: any) {
    if (error.response?.status === 404) {
      // Fallback Mock Data
      return [
        { id: "p1", name: "Twilio", region: "us-east", active: true, failover: false, successRate: 0.998, failureRate: 0.002, totalCalls: 1250400 },
        { id: "p2", name: "Telnyx", region: "us-west", active: true, failover: false, successRate: 0.996, failureRate: 0.004, totalCalls: 840200 },
        { id: "p3", name: "Plivo", region: "eu-central", active: true, failover: false, successRate: 0.995, failureRate: 0.005, totalCalls: 620100 },
        { id: "p4", name: "Bandwidth", region: "global", active: false, failover: true, successRate: 0.999, failureRate: 0.001, totalCalls: 12400 },
      ];
    }
    throw error;
  }
};

export default function Telecom() {
  const { data: providers, isLoading } = useQuery({
    queryKey: ["telecomProviders"],
    queryFn: fetchTelecomProviders,
    refetchInterval: 10000, // Poll every 10s for SIP trunk health
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Telecom · SIP</h1>
        <p className="text-sm text-muted-foreground">Carrier health, success rates, and active failover routing.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {providers?.map((p: any) => (
          <div key={p.id} className="rounded-xl border border-border bg-card p-5 shadow-sm">
            <div className="mb-3 flex items-center justify-between">
              <div>
                <div className="text-sm font-medium">{p.name}</div>
                <div className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{p.region}</div>
              </div>
              <div className="flex items-center gap-1.5">
                {p.failover && (<span className="inline-flex items-center gap-1 rounded-full bg-warning/10 px-2 py-0.5 text-[11px] font-bold tracking-wider uppercase text-warning"><Zap className="h-3 w-3" /> failover</span>)}
                <span className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase ${p.active ? "bg-success/15 text-success" : "bg-muted text-muted-foreground"}`}>
                  <span className={`h-1.5 w-1.5 rounded-full ${p.active ? "bg-success animate-pulse" : "bg-muted-foreground"}`} />
                  {p.active ? "active" : "standby"}
                </span>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-lg border border-border bg-background/40 p-3">
                <div className="text-[10px] uppercase tracking-wider text-muted-foreground">Success</div>
                <div className="text-xl font-semibold text-success tabular-nums">{fmtPct(p.successRate)}</div>
              </div>
              <div className="rounded-lg border border-border bg-background/40 p-3">
                <div className="text-[10px] uppercase tracking-wider text-muted-foreground">Failure</div>
                <div className="text-xl font-semibold text-destructive tabular-nums">{fmtPct(p.failureRate)}</div>
              </div>
            </div>
            <div className="mt-3 text-xs text-muted-foreground">{fmtNum(p.totalCalls)} calls (24h)</div>
          </div>
        ))}
      </div>
      <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
        <div className="mb-6 text-sm font-medium">Provider success comparison</div>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={providers}>
              <CartesianGrid stroke="hsl(var(--border))" strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
              <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} domain={[95, 100]} />
              <Tooltip cursor={{ fill: "hsl(var(--secondary))" }} contentStyle={{ background: "hsl(var(--card))", border: "1px solid hsl(var(--border))", borderRadius: 8, fontSize: 12, boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} />
              <Bar dataKey="successRate" fill="hsl(var(--primary))" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
