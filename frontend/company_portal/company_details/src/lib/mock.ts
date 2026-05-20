export type Sentiment = "positive" | "neutral" | "negative";
export type CallStatus = "live" | "completed" | "failed" | "missed";

export interface LiveCall {
  id: string;
  caller: string;
  campaign: string;
  intent: string;
  sentiment: Sentiment;
  status: CallStatus;
  startedAt: number;
}

const callers = [
  "+91 98•••• 12 04", "+91 88•••• 49 11", "+91 77•••• 03 56",
  "+91 99•••• 88 21", "+91 90•••• 33 78", "+91 81•••• 65 90",
];
const campaigns = ["Loan Offers Q4", "EdTech Demo Slots", "EMI Restructure", "Insurance Renewal"];
const intents = ["Interested", "Callback", "Not Now", "DND request", "Pricing inquiry", "Demo booked"];

const pick = <T,>(arr: T[]) => arr[Math.floor(Math.random() * arr.length)];

export const generateLiveCall = (): LiveCall => ({
  id: "C-" + Math.random().toString(36).slice(2, 8).toUpperCase(),
  caller: pick(callers),
  campaign: pick(campaigns),
  intent: pick(intents),
  sentiment: pick<Sentiment>(["positive", "neutral", "negative", "positive", "neutral"]),
  status: Math.random() > 0.4 ? "live" : "completed",
  startedAt: Date.now() - Math.floor(Math.random() * 1000 * 60 * 5),
});

export const seedLiveCalls = (n = 8): LiveCall[] =>
  Array.from({ length: n }, generateLiveCall);

export const trafficSeries = Array.from({ length: 7 }).map((_, i) => {
  const day = new Date();
  day.setDate(day.getDate() - (6 - i));
  return {
    day: day.toLocaleDateString("en", { weekday: "short" }),
    inbound: 800 + Math.floor(Math.random() * 600),
    outbound: 1200 + Math.floor(Math.random() * 900),
  };
});

export interface Campaign {
  id: string;
  name: string;
  type: "Sales" | "Support";
  leads: number;
  dialed: number;
  successRate: number;
  dialSpeed: number;
  status: "active" | "paused" | "draft";
}

export const mockCampaigns: Campaign[] = [
  { id: "cmp_01", name: "Loan Offers Q4", type: "Sales", leads: 12450, dialed: 8230, successRate: 0.18, dialSpeed: 42, status: "active" },
  { id: "cmp_02", name: "EdTech Demo Slots", type: "Sales", leads: 5400, dialed: 4900, successRate: 0.27, dialSpeed: 35, status: "active" },
  { id: "cmp_03", name: "EMI Restructure", type: "Support", leads: 3200, dialed: 1100, successRate: 0.41, dialSpeed: 22, status: "paused" },
  { id: "cmp_04", name: "Insurance Renewal", type: "Support", leads: 8900, dialed: 0, successRate: 0, dialSpeed: 0, status: "draft" },
];

export interface CallRow {
  id: string;
  caller: string;
  campaign: string;
  duration: string;
  status: "Completed" | "Failed" | "Missed" | "DNC";
  sentiment: Sentiment;
  rejection?: string;
}

const rejections = ["Not interested", "Wrong number", "Already a customer", "Asked for callback", "Language barrier"];

export const mockCalls: CallRow[] = Array.from({ length: 250 }).map((_, i) => ({
  id: "CL-" + (10000 + i),
  caller: pick(callers),
  campaign: pick(campaigns),
  duration: `${Math.floor(Math.random() * 5)}m ${Math.floor(Math.random() * 60)}s`,
  status: pick(["Completed", "Completed", "Completed", "Failed", "Missed", "DNC"] as const),
  sentiment: pick<Sentiment>(["positive", "neutral", "negative"]),
  rejection: Math.random() > 0.5 ? pick(rejections) : undefined,
}));

export const mockTranscript = [
  { who: "Agent", text: "Hi, this is Aria from Bharat Finance. Am I speaking with Mr. Sharma?" },
  { who: "Caller", text: "Yes, who is this again?" },
  { who: "Agent", text: "Aria — your AI assistant from Bharat Finance. We have a pre-approved loan offer at 8.4% for you. Do you have a moment?" },
  { who: "Caller", text: "How much can I get?" },
  { who: "Agent", text: "Up to ₹8 lakh, disbursed within 24 hours. Should I send the application link on WhatsApp?" },
  { who: "Caller", text: "Yes, please send it." },
];