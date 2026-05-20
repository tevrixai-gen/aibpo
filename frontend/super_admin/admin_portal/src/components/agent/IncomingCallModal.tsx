import { AnimatePresence, motion } from "framer-motion";
import { Phone, X } from "lucide-react";
import { useAgentStore } from "@/stores/agentStore";

export function IncomingCallModal() {
  const call = useAgentStore((s) => s.call);
  const customer = useAgentStore((s) => s.customer);
  const accept = useAgentStore((s) => s.accept);
  const reject = useAgentStore((s) => s.reject);
  return (
    <AnimatePresence>
      {call === "incoming" && customer && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 grid place-items-center bg-background/70 backdrop-blur-sm">
          <motion.div initial={{ opacity: 0, scale: 0.92, y: 12 }} animate={{ opacity: 1, scale: 1, y: 0 }} exit={{ opacity: 0, scale: 0.96 }} transition={{ type: "spring", stiffness: 320, damping: 26 }} className="w-[min(92vw,420px)] rounded-2xl border border-border bg-card p-6 shadow-[var(--shadow-elegant)]">
            <div className="flex items-center justify-center">
              <div className="relative">
                <span className="absolute inset-0 animate-pulse-ring rounded-full bg-primary/30" />
                <div className="relative grid h-16 w-16 place-items-center rounded-full" style={{ background: "var(--gradient-primary)" }}><Phone className="h-6 w-6 text-primary-foreground" /></div>
              </div>
            </div>
            <div className="mt-5 text-center">
              <div className="text-[10px] uppercase tracking-[0.2em] text-muted-foreground">Incoming transfer · AI handoff</div>
              <div className="mt-1 text-xl font-semibold">{customer.name}</div>
              <div className="mt-1 text-sm text-muted-foreground">{customer.phone}</div>
              <div className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-primary/20 bg-primary/10 px-2.5 py-0.5 text-xs text-primary">{customer.intent.label}</div>
            </div>
            <div className="mt-6 grid grid-cols-2 gap-3">
              <button onClick={reject} className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2.5 text-sm font-medium hover:bg-secondary"><X className="h-4 w-4" /> Reject</button>
              <button onClick={accept} className="inline-flex items-center justify-center gap-1.5 rounded-lg bg-success px-3 py-2.5 text-sm font-medium text-success-foreground hover:opacity-90"><Phone className="h-4 w-4" /> Accept</button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
