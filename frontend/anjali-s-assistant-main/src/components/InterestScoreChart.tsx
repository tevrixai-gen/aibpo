import {
  Area,
  AreaChart,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";

const data = [
  { label: "Greeting", score: 85 },
  { label: "Need ID", score: 72 },
  { label: "Explain", score: 90 },
  { label: "Concern", score: 60 },
  { label: "Resolve", score: 88 },
  { label: "Close", score: 95 },
];

const InterestScoreChart = () => {
  return (
    <div
      className="glass-panel mt-6 rounded-2xl p-6"
      style={{ animation: "fade-up-in 0.8s ease-out forwards" }}
    >
      <h3 className="mb-4 font-heading text-lg text-foreground">
        Interest Score
      </h3>
      <ResponsiveContainer width="100%" height={180}>
        <AreaChart data={data}>
          <defs>
            <linearGradient id="scoreGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="hsl(45 97% 56%)" stopOpacity={0.4} />
              <stop offset="95%" stopColor="hsl(45 97% 56%)" stopOpacity={0} />
            </linearGradient>
          </defs>
          <XAxis
            dataKey="label"
            tick={{ fill: "hsl(270 10% 55%)", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis hide domain={[0, 100]} />
          <Tooltip
            contentStyle={{
              background: "hsl(270 30% 10% / 0.9)",
              border: "1px solid hsl(0 0% 100% / 0.1)",
              borderRadius: 8,
              color: "hsl(0 0% 95%)",
              fontSize: 12,
            }}
          />
          <Area
            type="monotone"
            dataKey="score"
            stroke="hsl(45 97% 56%)"
            strokeWidth={2}
            fill="url(#scoreGrad)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};

export default InterestScoreChart;
