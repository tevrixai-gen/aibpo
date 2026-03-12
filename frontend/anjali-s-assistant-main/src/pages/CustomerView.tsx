import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import AnjaliMandala from "@/components/AnjaliMandala";
import ChatMessage from "@/components/ChatMessage";
import InterestScoreChart from "@/components/InterestScoreChart";
import { Send } from "lucide-react";

interface Message {
  sender: "anjali" | "customer";
  text: string;
}

const ANJALI_RESPONSES: Record<string, string> = {
  default:
    "I completely understand. Let me look into that for you. Could you share a few more details so I can give you the most accurate information?",
  greeting:
    "Hello! I'm Anjali from Fortune Financial. How can I brighten your day and help you with your loan queries?",
  loan: "Based on our current Prime Home Loan schema, the interest starts at 8.25% per annum for salaried professionals. The tenure is flexible — from 5 to 30 years. Would you like me to walk you through the eligibility?",
  emi: "For a ₹50 lakh loan at 8.25% over 20 years, your EMI would be approximately ₹42,800. I can help you explore lower EMI options with longer tenure if you'd prefer.",
  eligibility:
    "For our Home Loan, you'll need a minimum annual income of ₹5 lakhs, age between 21–60, and standard KYC documents — PAN, Aadhaar, and 6 months of bank statements. Shall I start your pre-qualification?",
  bye: "It was a pleasure talking to you! I've analyzed our chat, and I'll make sure your next experience is even better. Have a wonderful day! 🙏",
};

function getAnjaliResponse(text: string): string {
  const lower = text.toLowerCase();
  if (lower.includes("hello") || lower.includes("hi") || lower.includes("namaste"))
    return ANJALI_RESPONSES.greeting;
  if (lower.includes("loan") || lower.includes("interest") || lower.includes("rate"))
    return ANJALI_RESPONSES.loan;
  if (lower.includes("emi") || lower.includes("monthly"))
    return ANJALI_RESPONSES.emi;
  if (lower.includes("eligible") || lower.includes("qualify") || lower.includes("document"))
    return ANJALI_RESPONSES.eligibility;
  if (lower.includes("bye") || lower.includes("thank") || lower.includes("end"))
    return ANJALI_RESPONSES.bye;
  return ANJALI_RESPONSES.default;
}

const CustomerView = () => {
  const [callActive, setCallActive] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [showChart, setShowChart] = useState(false);
  const [rating, setRating] = useState<number | null>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const startCall = () => {
    setCallActive(true);
    setMessages([]);
    setShowChart(false);
    setRating(null);
    setTimeout(() => {
      setMessages([
        {
          sender: "anjali",
          text: "Hello! I'm Anjali from Fortune Financial. How can I brighten your day and help you with your loan queries? 🙏",
        },
      ]);
    }, 600);
  };

  const sendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { sender: "customer", text: userMsg }]);

    // Check for end-of-call
    const isEnding =
      userMsg.toLowerCase().includes("bye") ||
      userMsg.toLowerCase().includes("end") ||
      userMsg.toLowerCase().includes("thank");

    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        { sender: "anjali", text: getAnjaliResponse(userMsg) },
      ]);

      if (isEnding) {
        setTimeout(() => {
          setShowChart(true);
        }, 1200);
      }
    }, 800);
  };

  const handleRate = (star: number) => {
    setRating(star);
  };

  return (
    <div className="flex min-h-screen flex-col items-center bg-canvas-gradient px-4">
      {/* Top-right nav */}
      <button
        onClick={() => navigate("/admin")}
        className="fixed right-6 top-6 z-50 font-body text-xs text-muted-foreground transition-colors hover:text-foreground"
      >
        Admin →
      </button>

      {/* Main content */}
      <div className="flex w-full max-w-lg flex-1 flex-col items-center justify-center py-12">
        {/* Anjali Avatar */}
        <div className="mb-6">
          <AnjaliMandala active={callActive} size={callActive ? 180 : 140} />
        </div>

        {!callActive && (
          <div
            className="text-center"
            style={{ animation: "fade-up-in 0.5s ease-out forwards" }}
          >
            <h1 className="font-heading text-2xl text-foreground">Anjali</h1>
            <p className="mb-8 mt-2 font-body text-sm text-muted-foreground">
              Your BPO Intelligence Assistant
            </p>
            <Button
              onClick={startCall}
              className="h-14 rounded-xl bg-primary px-10 font-body text-base font-semibold text-primary-foreground transition-transform duration-200 hover:scale-[1.03] hover:bg-primary/90"
            >
              Start Call
            </Button>
          </div>
        )}

        {/* Chat transcript */}
        {callActive && (
          <div className="flex w-full flex-1 flex-col">
            <div className="flex-1 space-y-3 overflow-y-auto pb-4" style={{ maxHeight: "45vh" }}>
              {messages.map((msg, i) => (
                <ChatMessage key={i} sender={msg.sender} text={msg.text} index={i} />
              ))}
              <div ref={chatEndRef} />
            </div>

            {/* Rating */}
            {showChart && rating === null && (
              <div
                className="mb-4 flex items-center justify-center gap-2"
                style={{ animation: "fade-up-in 0.5s ease-out forwards" }}
              >
                <span className="mr-2 font-body text-sm text-muted-foreground">
                  Rate this call:
                </span>
                {[1, 2, 3, 4, 5].map((star) => (
                  <button
                    key={star}
                    onClick={() => handleRate(star)}
                    className="text-2xl transition-transform hover:scale-110"
                  >
                    {star <= 3 ? "☆" : "★"}
                  </button>
                ))}
              </div>
            )}

            {rating !== null && (
              <p
                className="mb-4 text-center font-body text-sm text-primary"
                style={{ animation: "fade-up-in 0.3s ease-out forwards" }}
              >
                Thank you for rating {rating}/5 ★
              </p>
            )}

            {/* Interest Score Chart */}
            {showChart && <InterestScoreChart />}

            {/* Input */}
            {!showChart && (
              <form onSubmit={sendMessage} className="mt-4 flex gap-2">
                <Input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Type your message…"
                  className="h-12 flex-1 border-border bg-muted/30 text-foreground placeholder:text-muted-foreground focus-visible:ring-primary"
                />
                <Button
                  type="submit"
                  size="icon"
                  className="h-12 w-12 rounded-xl bg-primary text-primary-foreground hover:bg-primary/90"
                >
                  <Send className="h-5 w-5" />
                </Button>
              </form>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default CustomerView;
