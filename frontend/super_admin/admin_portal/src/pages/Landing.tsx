import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ArrowRight, Activity, Headphones, ShieldCheck, Zap } from "lucide-react";

const features = [
  { icon: Activity, label: "Real-time telemetry", desc: "Sub-second visibility into 100k+ concurrent calls." },
  { icon: Zap, label: "Event-driven core", desc: "Stateless workers, deterministic routing, zero cold starts." },
  { icon: ShieldCheck, label: "Multi-tenant by design", desc: "Hard isolation, kill-switches, per-tenant quotas." },
  { icon: Headphones, label: "Hybrid AI + human", desc: "Seamless transfer with full conversation context." },
];

export default function Landing() {
  return (
    <div className="relative min-h-screen overflow-hidden bg-background">
      <div
        className="pointer-events-none absolute inset-0"
        style={{ background: "var(--gradient-glow)" }}
      />
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-primary/40 to-transparent" />

      <header className="relative z-10 mx-auto flex max-w-7xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg" style={{ background: "var(--gradient-primary)" }}>
            <span className="text-sm font-bold text-primary-foreground">V</span>
          </div>
          <span className="text-lg font-semibold tracking-tight">Voxis</span>
          <span className="ml-2 rounded-full border border-border bg-card/60 px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
            Control Plane
          </span>
        </div>
        <nav className="hidden items-center gap-8 text-sm text-muted-foreground md:flex">
          <a href="#platform" className="hover:text-foreground">Platform</a>
          <a href="#portals" className="hover:text-foreground">Portals</a>
          <a href="#status" className="hover:text-foreground">Status</a>
        </nav>
      </header>

      <main className="relative z-10 mx-auto max-w-7xl px-6 pb-24 pt-12">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: "easeOut" }}
          className="mx-auto max-w-3xl text-center"
        >
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-border bg-card/60 px-3 py-1 text-xs text-muted-foreground">
            <span className="relative flex h-1.5 w-1.5">
              <span className="absolute inset-0 animate-pulse-ring rounded-full bg-success/60" />
              <span className="relative h-1.5 w-1.5 rounded-full bg-success" />
            </span>
            All systems operational · 1,284 active calls
          </div>
          <h1 className="text-balance text-5xl font-semibold tracking-tight md:text-6xl">
            The control plane for <span className="gradient-text">AI voice operations</span>
          </h1>
          <p className="mt-5 text-pretty text-lg text-muted-foreground">
            Operate millions of AI-driven conversations with the precision of a NOC and the
            polish of a flagship product. Real-time, multi-tenant, FAANG-grade.
          </p>

          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link
              to={typeof window !== "undefined" && localStorage.getItem("super_admin_token") ? "/admin/dashboard" : "/login"}
              className="group inline-flex items-center gap-2 rounded-lg px-5 py-3 text-sm font-medium text-primary-foreground shadow-[var(--shadow-elegant)] transition-transform hover:scale-[1.02]"
              style={{ background: "var(--gradient-primary)" }}
            >
              Open Super Admin
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
            <Link
              to="/agent"
              className="inline-flex items-center gap-2 rounded-lg border border-border bg-card/60 px-5 py-3 text-sm font-medium text-foreground backdrop-blur transition-colors hover:bg-card"
            >
              Enter Agent Workspace
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </motion.div>

        <section id="platform" className="mt-24 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {features.map((f, i) => (
            <motion.div
              key={f.label}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 + i * 0.06, duration: 0.4 }}
              className="group rounded-xl border border-border bg-card/60 p-5 backdrop-blur transition-colors hover:border-primary/40"
            >
              <div className="mb-3 grid h-9 w-9 place-items-center rounded-lg border border-border bg-background/40 text-primary">
                <f.icon className="h-4 w-4" />
              </div>
              <div className="text-sm font-medium">{f.label}</div>
              <div className="mt-1 text-xs text-muted-foreground">{f.desc}</div>
            </motion.div>
          ))}
        </section>
      </main>
    </div>
  );
}