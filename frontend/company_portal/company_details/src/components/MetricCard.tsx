import { motion } from "framer-motion";
import { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  label: string;
  value: string | number;
  delta?: string;
  trend?: "up" | "down" | "neutral";
  icon: LucideIcon;
  live?: boolean;
  sublabel?: string;
}

export function MetricCard({ label, value, delta, trend = "neutral", icon: Icon, live, sublabel }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -2 }}
      transition={{ duration: 0.3 }}
      className="relative rounded-xl border border-border bg-card p-5 overflow-hidden group hover:border-primary/40 hover:shadow-glow transition-all"
    >
      <div className="absolute inset-0 bg-gradient-subtle opacity-0 group-hover:opacity-100 transition-opacity" />
      <div className="relative flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">{label}</span>
            {live && (
              <span className="flex items-center gap-1 text-[10px] font-semibold text-success uppercase">
                <span className="h-1.5 w-1.5 rounded-full bg-success animate-pulse" /> live
              </span>
            )}
          </div>
          <div className="mt-2 text-3xl font-bold tabular-nums tracking-tight">{value}</div>
          {sublabel && <div className="text-xs text-muted-foreground mt-1">{sublabel}</div>}
        </div>
        <div className="h-10 w-10 rounded-lg bg-gradient-subtle grid place-items-center">
          <Icon className="h-5 w-5 text-primary" />
        </div>
      </div>
      {delta && (
        <div className={cn(
          "relative mt-3 text-xs font-medium",
          trend === "up" && "text-success",
          trend === "down" && "text-destructive",
          trend === "neutral" && "text-muted-foreground"
        )}>
          {delta}
        </div>
      )}
    </motion.div>
  );
}