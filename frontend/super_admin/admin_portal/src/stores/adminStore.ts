import { create } from "zustand";
import { randomEvent } from "@/mocks/data";

export type LiveEvent = { ts: number; type: string; msg: string };

type Metrics = {
  activeCalls: number;
  monthlyRevenue: number;
  avgLatency: number;
  workerHealth: number;
};

type Point = { t: number; calls: number };

type AdminState = {
  metrics: Metrics;
  series: Point[];
  events: LiveEvent[];
  paused: boolean;
  start: () => void;
  stop: () => void;
  setPaused: (p: boolean) => void;
};

let timer: ReturnType<typeof setInterval> | null = null;

const initialSeries = (): Point[] => {
  const now = Date.now();
  return Array.from({ length: 60 }, (_, i) => ({
    t: now - (60 - i) * 1000,
    calls: Math.floor(900 + Math.sin(i / 4) * 180 + Math.random() * 120),
  }));
};

export const useAdminStore = create<AdminState>((set, get) => ({
  metrics: { activeCalls: 1284, monthlyRevenue: 482_300, avgLatency: 118, workerHealth: 99.2 },
  series: initialSeries(),
  events: [],
  paused: false,
  setPaused: (p) => set({ paused: p }),
  start: () => {
    if (timer) return;
    timer = setInterval(() => {
      const s = get();
      const now = Date.now();
      const nextCalls = Math.max(
        600,
        Math.min(2400, s.metrics.activeCalls + Math.round((Math.random() - 0.5) * 60))
      );
      const nextLatency = Math.max(70, Math.min(280, s.metrics.avgLatency + (Math.random() - 0.5) * 12));
      const nextRev = s.metrics.monthlyRevenue + Math.floor(Math.random() * 220);
      const nextHealth = Math.max(96, Math.min(100, s.metrics.workerHealth + (Math.random() - 0.5) * 0.2));
      const series = [...s.series.slice(-59), { t: now, calls: nextCalls }];
      const events = s.paused ? s.events : [randomEvent(), ...s.events].slice(0, 200);
      set({
        metrics: { activeCalls: nextCalls, monthlyRevenue: nextRev, avgLatency: nextLatency, workerHealth: nextHealth },
        series,
        events,
      });
    }, 1200);
  },
  stop: () => {
    if (timer) clearInterval(timer);
    timer = null;
  },
}));