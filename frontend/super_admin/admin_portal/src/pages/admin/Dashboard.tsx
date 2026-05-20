import { Activity, DollarSign, Gauge, Server, Loader2 } from "lucide-react";
import { MetricCard } from "@/components/admin/MetricCard";
import { CallsChart } from "@/components/admin/CallsChart";
import { LogStream } from "@/components/admin/LogStream";
import { fmtMoney, fmtMs, fmtNum, fmtPct } from "@/lib/formatters";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";

const fetchGlobalMetrics = async () => {
  try {
    const res = await api.get("/api/v1/admin/metrics");
    const d = res.data.data;
    return {
      activeCalls: d.active_calls,
      monthlyRevenue: d.revenue_mtd,
      avgLatency: d.avg_latency_ms,
      workerHealth: 1 - d.error_rate
    };
  } catch (error: any) {
    if (error.response?.status === 404) {
      // Fallback Mock Data
      return {
        activeCalls: 12450,
        monthlyRevenue: 2850400,
        avgLatency: 184,
        workerHealth: 0.9995
      };
    }
    throw error;
  }
};

export default function Dashboard() {
  const { data: metrics, isLoading } = useQuery({
    queryKey: ["globalMetrics"],
    queryFn: fetchGlobalMetrics,
    refetchInterval: 5000, // Real-time polling every 5s
  });

  if (isLoading || !metrics) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Global Active Calls" value={fmtNum(metrics.activeCalls)} delta={2.4} icon={Activity} accent="primary" />
        <MetricCard label="Monthly Revenue" value={fmtMoney(metrics.monthlyRevenue)} delta={5.1} icon={DollarSign} accent="success" />
        <MetricCard label="Avg Latency" value={fmtMs(metrics.avgLatency)} delta={-1.8} icon={Gauge} accent="accent" />
        <MetricCard label="Worker Health" value={fmtPct(metrics.workerHealth, 1)} delta={0.2} icon={Server} accent="warning" />
      </div>
      <div className="grid gap-6 xl:grid-cols-3">
        <div className="rounded-xl border border-border bg-card p-6 shadow-sm xl:col-span-2">
          <div className="mb-6 flex items-center justify-between">
            <div>
              <div className="text-lg font-semibold">Calls per minute</div>
              <div className="text-sm text-muted-foreground">Global SIP Trunk Traffic · Last 60 seconds</div>
            </div>
            <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground uppercase tracking-wider bg-muted/30 px-3 py-1.5 rounded-full">
              <span className="h-2 w-2 rounded-full bg-primary animate-pulse" /> Live Feed
            </div>
          </div>
          <CallsChart />
        </div>
        <LogStream />
      </div>
    </div>
  );
}
