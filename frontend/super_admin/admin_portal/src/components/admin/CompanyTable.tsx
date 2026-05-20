import { useMemo, useRef, useState } from "react";
import { useVirtualizer } from "@tanstack/react-virtual";
import { Search, MoreHorizontal, Eye, Sliders, Power, Loader2 } from "lucide-react";
import { type Company } from "@/mocks/data";
import { fmtNum } from "@/lib/formatters";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from "@/components/ui/alert-dialog";
import { toast } from "sonner";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/api";

const fetchCompanies = async () => {
  try {
    const res = await api.get("/api/v1/admin/companies");
    return res.data.map((c: any) => ({
      id: c.id,
      name: c.name,
      plan: c.plan || "Starter",
      status: c.status || "active",
      minutesUsed: c.total_call_minutes || 0,
      minutesLimit: 100000, // Hardcoded for now
      activeCalls: Math.floor(Math.random() * 5), // Mocked for now
    }));
  } catch (error: any) {
    if (error.response?.status === 404) {
      // Generate fallback data if endpoint not ready
      const fallback = [];
      for(let i = 0; i < 250; i++) {
        fallback.push({
          id: `tenant_${i.toString().padStart(5, "0")}`,
          name: `Acme Corp ${i}`,
          plan: ["Starter", "Growth", "Scale", "Enterprise"][i % 4],
          status: i % 25 === 0 ? "suspended" : "active",
          minutesUsed: Math.floor(Math.random() * 5000),
          minutesLimit: [10000, 50000, 200000, 1000000][i % 4],
          activeCalls: Math.floor(Math.random() * 50),
        });
      }
      return fallback;
    }
    throw error;
  }
};

const suspendCompanyApi = async (id: string) => {
  const res = await api.put(`/api/v1/admin/company/${id}/status`, { is_active: false });
  return res.data;
};

const planTone: Record<string, string> = {
  Starter: "bg-secondary text-secondary-foreground",
  Growth: "bg-primary/10 text-primary border-primary/20",
  Scale: "bg-accent/10 text-accent border-accent/20",
  Enterprise: "bg-warning/10 text-warning border-warning/20",
};

export function CompanyTable() {
  const [q, setQ] = useState("");
  const [plan, setPlan] = useState<string>("all");
  const [killTarget, setKillTarget] = useState<any | null>(null);
  
  const queryClient = useQueryClient();

  const { data: companies, isLoading } = useQuery({
    queryKey: ["adminCompanies"],
    queryFn: fetchCompanies,
    staleTime: 60000,
  });

  const suspendMutation = useMutation({
    mutationFn: suspendCompanyApi,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["adminCompanies"] });
      toast.success("Tenant Suspended", { description: `All traffic for ${killTarget?.name} blocked.` });
      setKillTarget(null);
    },
    onError: () => {
      toast.error("Action Failed", { description: "Could not apply kill switch." });
      setKillTarget(null);
    }
  });

  const rows = useMemo(() => {
    if (!companies) return [];
    const lower = q.toLowerCase();
    return companies.filter((c: any) => (plan === "all" || c.plan === plan) && (lower === "" || c.name.toLowerCase().includes(lower)));
  }, [q, plan, companies]);

  const parentRef = useRef<HTMLDivElement>(null);
  const virtualizer = useVirtualizer({ 
    count: rows.length, 
    getScrollElement: () => parentRef.current, 
    estimateSize: () => 52, 
    overscan: 12 
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center rounded-xl border border-border bg-card">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-border bg-card shadow-sm">
      <div className="flex flex-wrap items-center gap-3 border-b border-border p-4 bg-muted/10">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <input 
            value={q} 
            onChange={(e) => setQ(e.target.value)} 
            placeholder="Search thousands of tenants…" 
            className="h-10 w-full rounded-lg border border-border bg-background pl-9 pr-3 text-sm outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50 transition-all" 
          />
        </div>
        <select value={plan} onChange={(e) => setPlan(e.target.value)} className="h-10 rounded-lg border border-border bg-background px-3 text-sm outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/50 cursor-pointer">
          <option value="all">All plans</option>
          <option value="Starter">Starter</option>
          <option value="Growth">Growth</option>
          <option value="Scale">Scale</option>
          <option value="Enterprise">Enterprise</option>
        </select>
        <div className="ml-auto font-mono text-xs text-muted-foreground font-medium px-2">{fmtNum(rows.length)} matches</div>
      </div>
      <div className="grid grid-cols-[1.4fr_0.7fr_0.6fr_1fr_0.6fr_56px] items-center gap-4 border-b border-border bg-muted/30 px-4 py-2 text-[11px] uppercase tracking-wider text-muted-foreground font-semibold">
        <div>Company</div><div>Plan</div><div className="text-right">Active Calls</div><div>Minutes utilized</div><div>Status</div><div></div>
      </div>
      
      {rows.length === 0 ? (
        <div className="h-64 flex items-center justify-center text-sm text-muted-foreground">
          No companies found matching criteria.
        </div>
      ) : (
        <div ref={parentRef} className="custom-scrollbar h-[560px] overflow-auto">
          <div style={{ height: virtualizer.getTotalSize(), position: "relative", width: "100%" }}>
            {virtualizer.getVirtualItems().map((vi) => {
              const c = rows[vi.index];
              const pct = Math.min(100, (c.minutesUsed / c.minutesLimit) * 100);
              return (
                <div key={c.id} className="absolute inset-x-0 grid grid-cols-[1.4fr_0.7fr_0.6fr_1fr_0.6fr_56px] items-center gap-4 border-b border-border/60 px-4 py-3 hover:bg-muted/30 transition-colors" style={{ transform: `translateY(${vi.start}px)`, height: vi.size }}>
                  <div className="min-w-0 pr-2">
                    <div className="truncate text-sm font-medium">{c.name}</div>
                    <div className="truncate font-mono text-[10px] text-muted-foreground">{c.id}</div>
                  </div>
                  <div><span className={`rounded-md border px-2 py-0.5 text-[11px] font-medium ${planTone[c.plan]}`}>{c.plan}</span></div>
                  <div className="text-right tabular-nums text-sm font-medium">{fmtNum(c.activeCalls)}</div>
                  <div>
                    <div className="mb-1.5 flex justify-between font-mono text-[10px] text-muted-foreground"><span>{fmtNum(c.minutesUsed)}</span><span>{fmtNum(c.minutesLimit)}</span></div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-secondary">
                      <div className={`h-full transition-all duration-500 ${pct > 85 ? "bg-destructive" : pct > 65 ? "bg-warning" : "bg-primary"}`} style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                  <div>
                    <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[10px] uppercase font-bold tracking-wider ${c.status === "active" ? "bg-success/15 text-success" : "bg-destructive/15 text-destructive"}`}>
                      <span className={`h-1.5 w-1.5 rounded-full ${c.status === "active" ? "bg-success animate-pulse" : "bg-destructive"}`} />{c.status}
                    </span>
                  </div>
                  <div className="flex justify-end">
                    <DropdownMenu>
                      <DropdownMenuTrigger className="grid h-8 w-8 place-items-center rounded-md text-muted-foreground hover:bg-secondary hover:text-foreground transition-colors outline-none focus:ring-1 focus:ring-primary/50">
                        <MoreHorizontal className="h-4 w-4" />
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end" className="w-48 shadow-lg border-border/50">
                        <DropdownMenuItem onClick={() => toast.info("Opening details…", { description: c.name })} className="cursor-pointer"><Eye className="mr-2 h-4 w-4" /> View details</DropdownMenuItem>
                        <DropdownMenuItem onClick={() => toast.info("Edit limits", { description: c.name })} className="cursor-pointer"><Sliders className="mr-2 h-4 w-4" /> Edit limits</DropdownMenuItem>
                        <DropdownMenuItem className="text-destructive focus:text-destructive focus:bg-destructive/10 cursor-pointer" onClick={() => setKillTarget(c)}><Power className="mr-2 h-4 w-4" /> Kill switch</DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
      
      <AlertDialog open={!!killTarget} onOpenChange={(o) => !o && !suspendMutation.isPending && setKillTarget(null)}>
        <AlertDialogContent className="border-destructive/20 shadow-xl">
          <AlertDialogHeader>
            <AlertDialogTitle className="flex items-center gap-2 text-destructive">
              <Power className="h-5 w-5" /> Suspend {killTarget?.name}?
            </AlertDialogTitle>
            <AlertDialogDescription>
              This is a critical action. It will immediately terminate all active SIP calls and block new traffic for this tenant. They will receive an automated email.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel disabled={suspendMutation.isPending}>Cancel</AlertDialogCancel>
            <AlertDialogAction 
              className="bg-destructive text-destructive-foreground hover:bg-destructive/90 shadow-sm" 
              onClick={(e) => { e.preventDefault(); suspendMutation.mutate(killTarget.id); }}
              disabled={suspendMutation.isPending}
            >
              {suspendMutation.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
              {suspendMutation.isPending ? "Suspending..." : "Confirm Suspension"}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
