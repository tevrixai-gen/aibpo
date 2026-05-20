import { RadialBar, RadialBarChart, ResponsiveContainer, PolarAngleAxis } from "recharts";
import type { Node } from "@/mocks/data";

function Radial({ value, color }: { value: number; color: string }) {
  return (
    <div className="relative h-20 w-20">
      <ResponsiveContainer>
        <RadialBarChart innerRadius="70%" outerRadius="100%" data={[{ name: "v", value }]} startAngle={90} endAngle={-270}>
          <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
          <RadialBar background={{ fill: "hsl(var(--secondary))" }} dataKey="value" cornerRadius={8} fill={color} isAnimationActive={false} />
        </RadialBarChart>
      </ResponsiveContainer>
      <div className="absolute inset-0 grid place-items-center"><span className="text-sm font-semibold tabular-nums">{Math.round(value)}%</span></div>
    </div>
  );
}

export function NodeCard({ node }: { node: Node }) {
  const cpuColor = node.cpu > 80 ? "hsl(var(--destructive))" : node.cpu > 60 ? "hsl(var(--warning))" : "hsl(var(--primary))";
  const memColor = node.mem > 85 ? "hsl(var(--destructive))" : node.mem > 70 ? "hsl(var(--warning))" : "hsl(var(--accent))";
  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <div className="text-sm font-medium">{node.id}</div>
          <div className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{node.region}</div>
        </div>
        <span className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[11px] ${node.status === "healthy" ? "bg-success/10 text-success" : "bg-warning/10 text-warning"}`}>
          <span className={`h-1.5 w-1.5 rounded-full ${node.status === "healthy" ? "bg-success" : "bg-warning"}`} />{node.status}
        </span>
      </div>
      <div className="flex items-center gap-4">
        <div className="flex flex-col items-center gap-1"><Radial value={node.cpu} color={cpuColor} /><span className="text-[10px] uppercase tracking-wider text-muted-foreground">CPU</span></div>
        <div className="flex flex-col items-center gap-1"><Radial value={node.mem} color={memColor} /><span className="text-[10px] uppercase tracking-wider text-muted-foreground">MEM</span></div>
        <div className="flex-1 space-y-2">
          <div><div className="text-[10px] uppercase tracking-wider text-muted-foreground">Active calls</div><div className="text-lg font-semibold tabular-nums">{node.calls}</div></div>
          <div><div className="text-[10px] uppercase tracking-wider text-muted-foreground">WS connections</div><div className="text-lg font-semibold tabular-nums">{node.ws.toLocaleString()}</div></div>
        </div>
      </div>
    </div>
  );
}
