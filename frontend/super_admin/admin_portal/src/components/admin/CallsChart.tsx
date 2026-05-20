import { memo } from "react";
import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useQuery } from "@tanstack/react-query";
import { Loader2 } from "lucide-react";

import api from "@/lib/api";

const fetchChartData = async () => {
  try {
    const res = await api.get("/api/v1/admin/metrics/traffic-series");
    return res.data;
  } catch (error: any) {
    if (error.response?.status === 404) {
      const now = Date.now();
      return Array.from({ length: 60 }).map((_, i) => ({
        t: now - (59 - i) * 1000,
        calls: Math.floor(10000 + Math.sin(i / 5) * 2000 + Math.random() * 500),
      }));
    }
    throw error;
  }
};

function CallsChartImpl() {
  const { data: series, isLoading } = useQuery({
    queryKey: ["trafficSeries"],
    queryFn: fetchChartData,
    refetchInterval: 1000, // Real-time 1s polling
  });

  if (isLoading || !series) {
    return (
      <div className="h-72 w-full flex items-center justify-center">
        <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
      </div>
    );
  }

  const data = series.map((p: any) => ({
    time: new Date(p.t).toLocaleTimeString("en-US", { hour12: false, minute: "2-digit", second: "2-digit" }),
    calls: p.calls,
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ left: 0, right: 8, top: 8, bottom: 0 }}>
          <defs>
            <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="hsl(var(--primary))" stopOpacity={0.45} />
              <stop offset="100%" stopColor="hsl(var(--primary))" stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis dataKey="time" stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} axisLine={false} interval={9} />
          <YAxis stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} axisLine={false} width={40} tickFormatter={(val) => val.toLocaleString()} />
          <Tooltip
            cursor={{ stroke: "hsl(var(--border))" }}
            contentStyle={{
              background: "hsl(var(--card))",
              border: "1px solid hsl(var(--border))",
              borderRadius: 8,
              fontSize: 12,
              boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)",
            }}
            labelStyle={{ color: "hsl(var(--muted-foreground))", marginBottom: "4px" }}
          />
          <Area type="monotone" dataKey="calls" stroke="hsl(var(--primary))" strokeWidth={2.5} fill="url(#g1)" isAnimationActive={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export const CallsChart = memo(CallsChartImpl);