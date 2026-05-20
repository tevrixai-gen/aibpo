import { useEffect } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { Softphone } from "@/components/agent/Softphone";
import { Transcript } from "@/components/agent/Transcript";
import { CustomerContext } from "@/components/agent/CustomerContext";
import { ActionBar } from "@/components/agent/ActionBar";
import { IncomingCallModal } from "@/components/agent/IncomingCallModal";
import { useAgentStore } from "@/stores/agentStore";

export default function Workspace() {
  const ring = useAgentStore((s) => s.ringIncoming);
  const call = useAgentStore((s) => s.call);
  useEffect(() => { const t = setTimeout(() => ring(), 1500); return () => clearTimeout(t); }, [ring]);
  return (
    <div className="flex h-screen flex-col bg-background">
      <Softphone />
      <div className="flex items-center justify-between border-b border-border px-4 py-2">
        <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground"><ArrowLeft className="h-3.5 w-3.5" /> Portals</Link>
        <div className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{call === "active" ? "On call" : call === "incoming" ? "Ringing" : "Idle"}</div>
      </div>
      <div className="grid min-h-0 flex-1 grid-cols-1 gap-4 p-4 lg:grid-cols-[1.4fr_1fr]"><Transcript /><CustomerContext /></div>
      <ActionBar />
      <IncomingCallModal />
    </div>
  );
}
