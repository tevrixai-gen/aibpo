export const fmtNum = (n: number) => new Intl.NumberFormat("en-US").format(Math.round(n));
export const fmtMoney = (n: number) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);
export const fmtPct = (n: number, d = 1) => `${n.toFixed(d)}%`;
export const fmtMs = (n: number) => `${Math.round(n)}ms`;
export const fmtTime = (d: Date | number) =>
  new Date(d).toLocaleTimeString("en-US", { hour12: false });

export const clsBucket = (v: number, good: number, warn: number) =>
  v < good ? "success" : v < warn ? "warning" : "destructive";