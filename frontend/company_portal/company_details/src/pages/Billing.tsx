import { Check, Sparkles, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useQuery } from "@tanstack/react-query";

import { apiClient } from "@/lib/api";

// --- FAANG-Level API Integration ---
const API_BASE_URL = "/companies/me";

const fetchBillingStats = async () => {
  const res = await apiClient(`${API_BASE_URL}/billing`);
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch billing stats");
  
  if (res.status === 404) {
    // Fallback Mock Data
    return {
      usedMinutes: 48210,
      limitMinutes: 80000,
      planName: "Scale",
      planFeatures: "80,000 minutes · 100 concurrent calls · all integrations",
      costPerMin: "₹8.50",
      overagePerMin: "₹12.00 / min",
      renewalDate: "May 28, 2026"
    };
  }
  return res.json();
};

export default function Billing() {
  const { data: billing, isLoading } = useQuery({
    queryKey: ["billing"],
    queryFn: fetchBillingStats,
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  const { usedMinutes, limitMinutes, planName, planFeatures, costPerMin, overagePerMin, renewalDate } = billing;
  const pct = Math.min((usedMinutes / limitMinutes) * 100, 100);

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Billing & Usage</h1>
        <p className="text-sm text-muted-foreground">Manage your plan, track minute utilization, and view invoices.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 rounded-xl border border-border bg-card p-8 relative overflow-hidden shadow-sm">
          <div className="absolute -top-32 -right-32 h-80 w-80 rounded-full bg-primary opacity-[0.08] blur-3xl" />
          <div className="relative z-10">
            <div className="flex items-center gap-2 text-[10px] uppercase font-bold tracking-widest text-primary">
              <Sparkles className="h-3.5 w-3.5" /> Current Plan
            </div>
            <h2 className="text-4xl font-extrabold mt-2 tracking-tight">{planName}</h2>
            <p className="text-sm text-muted-foreground mt-1.5">{planFeatures}</p>

            <div className="mt-8 bg-background/50 rounded-xl p-5 border border-border/50">
              <div className="flex justify-between text-sm mb-3">
                <span className="text-muted-foreground font-medium">Minutes utilized this billing cycle</span>
                <span className="font-bold tabular-nums">{usedMinutes.toLocaleString()} / {limitMinutes.toLocaleString()}</span>
              </div>
              <div className="h-2.5 rounded-full bg-muted overflow-hidden">
                <div className="h-full bg-primary transition-all duration-1000 ease-out" style={{ width: `${pct}%` }} />
              </div>
              <p className="text-xs text-muted-foreground mt-3 text-right">
                {Math.round(100 - pct)}% remaining until overage rates apply
              </p>
            </div>

            <div className="mt-8 grid grid-cols-3 gap-6 text-sm border-t border-border pt-6">
              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">Base Cost</div>
                <div className="font-bold text-lg tabular-nums">{costPerMin} <span className="text-xs text-muted-foreground font-normal">/ min</span></div>
              </div>
              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">Overage Rate</div>
                <div className="font-bold text-lg tabular-nums">{overagePerMin}</div>
              </div>
              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">Renews On</div>
                <div className="font-bold text-lg">{renewalDate}</div>
              </div>
            </div>
          </div>
        </div>

        <div className="rounded-xl border-2 border-primary/20 bg-card p-8 shadow-lg flex flex-col relative overflow-hidden">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary to-primary-foreground" />
          
          <div className="text-[10px] uppercase tracking-widest text-primary font-bold mb-2">Upgrade</div>
          <h3 className="text-3xl font-extrabold">Enterprise</h3>
          <p className="text-sm text-muted-foreground mt-2">Unlimited minutes, dedicated SIP trunks, and guaranteed SLAs.</p>
          
          <ul className="mt-6 space-y-3 text-sm flex-1">
            {["Unlimited concurrent calls", "Dedicated infra & SIP", "24/7 SLA support", "On-prem LLM deployment option"].map((f) => (
              <li key={f} className="flex items-start gap-3">
                <Check className="h-4 w-4 text-success shrink-0 mt-0.5" /> 
                <span className="font-medium text-foreground/80">{f}</span>
              </li>
            ))}
          </ul>
          
          <Button className="w-full mt-8 bg-primary text-primary-foreground shadow-md hover:shadow-primary/20 text-md py-6">
            Talk to Sales Team
          </Button>
        </div>
      </div>
    </div>
  );
}