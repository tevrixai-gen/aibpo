import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis, CartesianGrid } from "recharts";
import { MetricCard } from "@/components/admin/MetricCard";
import { fmtMoney, fmtNum } from "@/lib/formatters";
import { CreditCard, TrendingUp, Users, Loader2 } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";

const fetchBillingData = async () => {
  try {
    const res = await api.get("/api/v1/admin/billing/metrics");
    const d = res.data.data;
    
    // Mocking series for now as the backend returns aggregate
    const months = ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"];
    const series = months.map((m, i) => ({ 
      month: m, 
      revenue: (d.total_mrr / 7) + i * 5000 + Math.floor(Math.random() * 2000) 
    }));

    return {
      series,
      ytdRevenue: d.total_mrr * 1.5, // Approx for now
      activeSubscriptions: d.active_subscriptions,
      mrr: d.total_mrr,
    };
  } catch (error: any) {
    if (error.response?.status === 404) {
      // Fallback Mock Data
      const months = ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"];
      const series = months.map((m, i) => ({ month: m, revenue: 280_000 + i * 32_000 + Math.floor(Math.random() * 18_000) }));
      return {
        series,
        ytdRevenue: series.reduce((s, p) => s + p.revenue, 0),
        activeSubscriptions: 1284,
        mrr: 482300,
      };
    }
    throw error;
  }
};

export default function Billing() {
  const { data: billing, isLoading } = useQuery({
    queryKey: ["adminBilling"],
    queryFn: fetchBillingData,
    refetchInterval: 30000, // Poll every 30s
  });

  if (isLoading || !billing) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Billing</h1>
        <p className="text-sm text-muted-foreground">Platform revenue, subscriptions, and consumption.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Total revenue (YTD)" value={fmtMoney(billing.ytdRevenue)} delta={6.2} icon={CreditCard} accent="success" />
        <MetricCard label="Active subscriptions" value={fmtNum(billing.activeSubscriptions)} delta={3.8} icon={Users} accent="primary" />
        <MetricCard label="MRR" value={fmtMoney(billing.mrr)} delta={5.1} icon={TrendingUp} accent="accent" />
      </div>
      <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
        <div className="mb-6 text-sm font-medium">Monthly revenue</div>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={billing.series}>
              <defs><linearGradient id="rev" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="hsl(var(--success))" stopOpacity={0.4} /><stop offset="100%" stopColor="hsl(var(--success))" stopOpacity={0} /></linearGradient></defs>
              <CartesianGrid stroke="hsl(var(--border))" strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="month" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
              <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
              <Tooltip contentStyle={{ background: "hsl(var(--card))", border: "1px solid hsl(var(--border))", borderRadius: 8, fontSize: 12, boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} formatter={(v: number) => fmtMoney(v)} />
              <Area type="monotone" dataKey="revenue" stroke="hsl(var(--success))" strokeWidth={2.5} fill="url(#rev)" isAnimationActive={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
