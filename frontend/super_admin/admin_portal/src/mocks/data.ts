const PLANS = ["Starter", "Growth", "Scale", "Enterprise"] as const;
const STATUSES = ["active", "active", "active", "active", "suspended"] as const;
const COMPANY_PREFIXES = ["Nimbus", "Atlas", "Helix", "Vertex", "Quanta", "Lumen", "Orbit", "Forge", "Pulse", "Echo", "Cobalt", "Mosaic", "Specter", "Nova", "Bridge", "Kairo", "Zenith", "Polar", "Drift", "Aether"];
const COMPANY_SUFFIXES = ["Capital", "Lending", "EdTech", "Health", "Logistics", "Telecom", "Insure", "Realty", "Auto", "Pay"];

function rng(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 0xffffffff;
  };
}

export type Company = {
  id: string;
  name: string;
  plan: typeof PLANS[number];
  activeCalls: number;
  minutesUsed: number;
  minutesLimit: number;
  status: typeof STATUSES[number];
  mrr: number;
};

export function generateCompanies(count = 250): Company[] {
  const r = rng(42);
  return Array.from({ length: count }, (_, i) => {
    const name = `${COMPANY_PREFIXES[Math.floor(r() * COMPANY_PREFIXES.length)]} ${COMPANY_SUFFIXES[Math.floor(r() * COMPANY_SUFFIXES.length)]}`;
    const plan = PLANS[Math.floor(r() * PLANS.length)];
    const limit = plan === "Enterprise" ? 500000 : plan === "Scale" ? 100000 : plan === "Growth" ? 25000 : 5000;
    return {
      id: `co_${String(i).padStart(5, "0")}`,
      name,
      plan,
      activeCalls: Math.floor(r() * (plan === "Enterprise" ? 240 : plan === "Scale" ? 80 : 20)),
      minutesUsed: Math.floor(r() * limit),
      minutesLimit: limit,
      status: STATUSES[Math.floor(r() * STATUSES.length)],
      mrr: Math.floor(r() * 9000) + (plan === "Enterprise" ? 12000 : plan === "Scale" ? 3500 : 600),
    };
  });
}

export type Node = {
  id: string;
  region: string;
  cpu: number;
  mem: number;
  calls: number;
  ws: number;
  status: "healthy" | "degraded" | "down";
};

const REGIONS = ["us-east-1", "us-west-2", "eu-west-1", "eu-central-1", "ap-south-1", "ap-southeast-1", "sa-east-1", "ap-northeast-1"];

export function generateNodes(): Node[] {
  const r = rng(7);
  return REGIONS.map((region, i) => {
    const cpu = 18 + r() * 70;
    const mem = 30 + r() * 55;
    return {
      id: `node-${i + 1}`,
      region,
      cpu,
      mem,
      calls: Math.floor(r() * 320),
      ws: Math.floor(r() * 1200) + 200,
      status: cpu > 85 || mem > 90 ? "degraded" : "healthy",
    };
  });
}

export type Provider = {
  id: string;
  name: string;
  region: string;
  successRate: number;
  failureRate: number;
  totalCalls: number;
  active: boolean;
  failover: boolean;
};

export const providers: Provider[] = [
  { id: "twilio", name: "Twilio", region: "Global", successRate: 99.2, failureRate: 0.8, totalCalls: 184_293, active: true, failover: false },
  { id: "exotel", name: "Exotel", region: "APAC", successRate: 98.4, failureRate: 1.6, totalCalls: 92_417, active: true, failover: true },
  { id: "plivo", name: "Plivo", region: "Global", successRate: 97.9, failureRate: 2.1, totalCalls: 41_088, active: true, failover: false },
  { id: "vonage", name: "Vonage", region: "EU", successRate: 99.0, failureRate: 1.0, totalCalls: 27_910, active: false, failover: true },
];

export const intents = [
  { label: "Loan inquiry", color: "primary" },
  { label: "EdTech enrollment", color: "accent" },
  { label: "EMI offer", color: "success" },
  { label: "Support escalation", color: "warning" },
  { label: "Insurance renewal", color: "primary" },
];

export const callerNames = [
  "Priya Sharma", "Arjun Mehta", "Rahul Verma", "Sneha Iyer", "Vikram Singh",
  "Ananya Rao", "Karan Patel", "Neha Gupta", "Rohan Kapoor", "Ishita Joshi",
];

const TRANSCRIPT_BANK = [
  { who: "ai", text: "Hi, this is Voxis from Nimbus Capital. Am I speaking with the right person regarding your loan inquiry?" },
  { who: "customer", text: "Yes, that's me. I applied online last week." },
  { who: "ai", text: "Great. I see your application for ₹5,00,000 over 36 months. I can offer 11.4% APR with no prepayment fees." },
  { who: "customer", text: "Hmm, I was hoping for something under 11%." },
  { who: "ai", text: "Understood. Would it help if I connect you with a human specialist who can review eligibility for our preferred-rate program?" },
  { who: "customer", text: "Yes please, that would be helpful." },
];

export const seedTranscript = TRANSCRIPT_BANK;

const EVENT_TYPES = [
  "CALL_CONNECTED", "AI_RESPONSE_SENT", "INTENT_DETECTED", "CRM_UPDATED",
  "TRANSFER_REQUESTED", "CALL_ENDED", "BILLING_LOGGED", "SIP_HANDSHAKE_OK",
  "WORKER_HEARTBEAT", "RECORDING_UPLOADED",
] as const;

export function randomEvent() {
  const t = EVENT_TYPES[Math.floor(Math.random() * EVENT_TYPES.length)];
  const co = `co_${String(Math.floor(Math.random() * 250)).padStart(5, "0")}`;
  const ms = Math.floor(40 + Math.random() * 220);
  return { ts: Date.now(), type: t, msg: `${t} company=${co} latency=${ms}ms` };
}