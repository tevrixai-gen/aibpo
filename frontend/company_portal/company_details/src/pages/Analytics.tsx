import { useMemo, useRef, useState } from "react";
import { useVirtualizer } from "@tanstack/react-virtual";
import { ChevronDown, Search, Play, Loader2 } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { SentimentBadge } from "@/components/SentimentBadge";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { useQuery } from "@tanstack/react-query";

import { apiClient } from "@/lib/api";

// --- FAANG-Level API Integration ---
const API_BASE_URL = "/companies/me";

const fetchCallHistory = async () => {
  const res = await apiClient(`${API_BASE_URL}/analytics/calls`);
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch call history");
  
  if (res.status === 404) {
    // Fallback Mock Data for UI demonstration
    return Array.from({ length: 50 }).map((_, i) => ({
      id: `CALL-${1000 + i}`,
      caller: `+1 (555) ${Math.floor(1000 + Math.random() * 9000)}`,
      campaign: "Q4 Leads",
      duration: "2:14",
      status: i % 5 === 0 ? "Failed" : i % 7 === 0 ? "Missed" : "Completed",
      sentiment: i % 3 === 0 ? "negative" : "positive",
      rejection: i % 5 === 0 ? "Not interested" : null,
    }));
  }
  return res.json();
};

const fetchTranscript = async (callId: string) => {
  const res = await apiClient(`${API_BASE_URL}/analytics/calls/${callId}/transcript`);
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch transcript");
  
  if (res.status === 404) {
    return [
      { who: "Agent", text: "Hi, am I speaking with John?" },
      { who: "Customer", text: "Yes, who is this?" },
      { who: "Agent", text: "I'm calling from Acme Corp regarding your recent inquiry. Do you have a moment?" },
      { who: "Customer", text: "Actually, I'm a bit busy right now. And I think it's too expensive anyway." },
    ];
  }
  return res.json();
};

export default function Analytics() {
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("all");
  const [expanded, setExpanded] = useState<string | null>(null);
  const parentRef = useRef<HTMLDivElement>(null);

  const { data: calls, isLoading } = useQuery({
    queryKey: ["callHistory"],
    queryFn: fetchCallHistory,
  });

  const { data: transcript, isLoading: isTranscriptLoading } = useQuery({
    queryKey: ["transcript", expanded],
    queryFn: () => fetchTranscript(expanded as string),
    enabled: !!expanded, // Only fetch when a row is expanded
  });

  const data = useMemo(() => {
    if (!calls) return [];
    return calls.filter((c: any) => {
      const matchQ = !q || c.id.toLowerCase().includes(q.toLowerCase()) || c.caller.includes(q) || c.campaign.toLowerCase().includes(q.toLowerCase());
      const matchS = status === "all" || c.status.toLowerCase() === status.toLowerCase();
      return matchQ && matchS;
    });
  }, [q, status, calls]);

  const rowVirtualizer = useVirtualizer({
    count: data.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 56,
    overscan: 8,
  });

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Call Analytics</h1>
        <p className="text-sm text-muted-foreground">{calls?.length.toLocaleString() || 0} historical calls · Real-time transcripts and audio playback.</p>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input 
            value={q} 
            onChange={(e) => setQ(e.target.value)} 
            placeholder="Search call ID, caller phone, or campaign…" 
            className="pl-9 bg-card border-border shadow-sm" 
          />
        </div>
        <Select value={status} onValueChange={setStatus}>
          <SelectTrigger className="w-[180px] bg-card shadow-sm"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Statuses</SelectItem>
            <SelectItem value="completed">Completed (Lead)</SelectItem>
            <SelectItem value="failed">Failed / Rejected</SelectItem>
            <SelectItem value="missed">Missed / Voicemail</SelectItem>
            <SelectItem value="dnc">DNC Scrubbed</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="rounded-xl border border-border bg-card overflow-hidden shadow-sm">
        <div className="grid grid-cols-[120px_140px_100px_120px_120px_1fr_40px] gap-4 px-5 py-3 bg-muted/30 text-xs font-semibold uppercase tracking-wider text-muted-foreground border-b border-border">
          <span>Call ID</span><span>Caller</span><span>Duration</span><span>Status</span><span>Sentiment</span><span>Rejection Reason</span><span></span>
        </div>
        
        {data.length === 0 ? (
          <div className="h-32 flex items-center justify-center text-sm text-muted-foreground">
            No calls match your filters.
          </div>
        ) : (
          <div ref={parentRef} className="h-[450px] overflow-auto custom-scrollbar">
            <div style={{ height: rowVirtualizer.getTotalSize(), position: "relative" }}>
              {rowVirtualizer.getVirtualItems().map((vi) => {
                const c = data[vi.index];
                const isOpen = expanded === c.id;
                return (
                  <div
                    key={c.id}
                    style={{ position: "absolute", top: 0, left: 0, right: 0, transform: `translateY(${vi.start}px)` }}
                  >
                    <button
                      onClick={() => setExpanded(isOpen ? null : c.id)}
                      className={cn(
                        "w-full grid grid-cols-[120px_140px_100px_120px_120px_1fr_40px] gap-4 px-5 py-3.5 text-sm text-left hover:bg-muted/20 border-b border-border transition-colors",
                        isOpen && "bg-muted/10 border-l-2 border-l-primary"
                      )}
                    >
                      <span className="font-mono text-xs text-muted-foreground">{c.id}</span>
                      <span className="font-mono text-xs font-medium">{c.caller}</span>
                      <span className="tabular-nums text-muted-foreground">{c.duration}</span>
                      <span className={cn(
                        "text-xs font-semibold tracking-wide",
                        c.status === "Completed" && "text-success",
                        c.status === "Failed" && "text-destructive",
                        c.status === "Missed" && "text-warning",
                        c.status === "DNC" && "text-muted-foreground"
                      )}>{c.status}</span>
                      <span><SentimentBadge value={c.sentiment} /></span>
                      <span className="text-muted-foreground truncate text-xs">{c.rejection ?? "—"}</span>
                      <ChevronDown className={cn("h-4 w-4 text-muted-foreground transition-transform duration-200", isOpen && "rotate-180 text-primary")} />
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {expanded && (
        <div className="rounded-xl border border-border bg-card p-6 grid grid-cols-1 lg:grid-cols-2 gap-6 animate-in slide-in-from-top-4 duration-300 shadow-lg">
          <div className="flex flex-col max-h-80">
            <h4 className="font-semibold mb-4 text-lg">Call Transcript</h4>
            {isTranscriptLoading ? (
              <div className="flex-1 flex items-center justify-center">
                <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
              </div>
            ) : (
              <div className="space-y-3 text-sm flex-1 overflow-y-auto pr-3 custom-scrollbar">
                {transcript?.map((t: any, i: number) => (
                  <div key={i} className={cn("flex gap-3", t.who === "Agent" ? "flex-row" : "flex-row-reverse")}>
                    <span className={cn(
                      "rounded-2xl px-4 py-2.5 max-w-[85%] shadow-sm",
                      t.who === "Agent" 
                        ? "bg-primary/10 border border-primary/20 text-foreground rounded-tl-sm" 
                        : "bg-muted text-foreground rounded-tr-sm"
                    )}>
                      <span className="block text-[10px] uppercase tracking-wider mb-1 opacity-60 font-semibold">{t.who}</span>
                      {t.text}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
          
          <div>
            <h4 className="font-semibold mb-4 text-lg">Audio Playback</h4>
            <div className="rounded-xl border border-border bg-background p-6 flex items-center gap-4 shadow-inner">
              <Button size="icon" className="bg-primary text-primary-foreground rounded-full h-12 w-12 shadow-md hover:shadow-primary/30 transition-all hover:scale-105">
                <Play className="h-5 w-5 ml-1" />
              </Button>
              <div className="flex-1">
                <div className="flex items-end gap-[2px] h-10">
                  {Array.from({ length: 80 }).map((_, i) => (
                    <div key={i} className="flex-1 bg-primary/40 rounded-sm" style={{ height: `${20 + Math.abs(Math.sin(i)) * 80}%` }} />
                  ))}
                </div>
                <div className="flex justify-between text-xs text-muted-foreground mt-2 font-mono">
                  <span>0:00</span><span>2:14</span>
                </div>
              </div>
            </div>

            <div className="mt-6 pt-6 border-t border-border grid grid-cols-2 gap-4">
               <div>
                 <span className="block text-xs text-muted-foreground mb-1">Detected Intent</span>
                 <span className="text-sm font-medium">Pricing Inquiry</span>
               </div>
               <div>
                 <span className="block text-xs text-muted-foreground mb-1">Manager Review</span>
                 <Button variant="outline" size="sm" className="w-full">Request Human QA</Button>
               </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}