import { useEffect, useState } from "react";
import { generateLiveCall, LiveCall, seedLiveCalls } from "@/lib/mock";

export function useLiveCalls(initial = 8) {
  const [calls, setCalls] = useState<LiveCall[]>(() => seedLiveCalls(initial));

  useEffect(() => {
    const t = setInterval(() => {
      setCalls((prev) => {
        const next = [generateLiveCall(), ...prev].slice(0, 12);
        return next;
      });
    }, 3500);
    return () => clearInterval(t);
  }, []);

  return calls;
}

export function useLatency() {
  const [latency, setLatency] = useState(118);
  useEffect(() => {
    const t = setInterval(() => {
      setLatency(90 + Math.floor(Math.random() * 80));
    }, 2000);
    return () => clearInterval(t);
  }, []);
  return latency;
}

export function useActiveCallCount() {
  const [count, setCount] = useState(47);
  useEffect(() => {
    const t = setInterval(() => {
      setCount((c) => Math.max(20, Math.min(120, c + (Math.random() > 0.5 ? 1 : -1) * Math.ceil(Math.random() * 4))));
    }, 1800);
    return () => clearInterval(t);
  }, []);
  return count;
}