"""
app/telephony/call_flow_engine.py
===================================
Redis-Based Dynamic Call Flow Engine

Intent classification → state machine → contextual LLM prompt.
All lookups are Redis O(1) — zero DB calls in the call path.
"""

import json
import logging
import re
from typing import Optional

from app.core.redis import redis_client

logger = logging.getLogger(__name__)

FLOW_CACHE_TTL = 3600

# ── Intent Patterns ────────────────────────────────────────────────────────
INTENT_PATTERNS = {
    "refund":       [r"\brefund\b", r"\bmoney back\b", r"\bcancel.*order\b"],
    "complaint":    [r"\bcomplain\b", r"\bnot working\b", r"\bunhappy\b", r"\bterrible\b"],
    "billing":      [r"\bbill\b", r"\binvoice\b", r"\bcharge\b", r"\bpayment\b"],
    "account":      [r"\baccount\b", r"\blogin\b", r"\bpassword\b", r"\bblock\b"],
    "escalate":     [r"\bhuman\b", r"\bagent\b", r"\bsupervisor\b", r"\bmanager\b"],
    "greeting":     [r"^hi\b", r"^hello\b", r"^hey\b", r"^namaste"],
    "confirmation": [r"^yes\b", r"^yeah\b", r"^ok\b", r"^okay\b", r"^sure\b"],
    "denial":       [r"^no\b", r"^nope\b", r"^incorrect\b"],
    "loan":         [r"\bloan\b", r"\bemi\b", r"\binterest\b", r"\bcredit\b"],
    "order":        [r"\border\b", r"\btrack\b", r"\bdelivery\b", r"\bshipping\b"],
}

INTENT_HINTS = {
    "refund":    "Customer wants a refund. Be empathetic. Follow refund policy.",
    "complaint": "Customer is frustrated. Acknowledge, apologize, offer solutions.",
    "billing":   "Billing question. Be accurate and clear with amounts.",
    "escalate":  "Customer wants a human. Acknowledge and prepare warm transfer.",
    "general":   "Answer helpfully and concisely in 1-2 sentences.",
}

DEFAULT_FLOW = {
    "name": "default",
    "states": {
        "start":    {"action": "ask", "prompt": "How can I help you today?", "next": "listen"},
        "listen":   {"action": "llm", "context": "general_support", "next": "listen"},
        "escalate": {"action": "transfer", "message": "Connecting you with a specialist now.", "next": "end"},
        "end":      {"action": "hangup", "message": "Thank you for calling. Have a great day!"},
    },
}


class IntentClassifier:
    @staticmethod
    def classify(text: str) -> tuple[str, float]:
        t = text.lower().strip()
        for intent, patterns in INTENT_PATTERNS.items():
            for p in patterns:
                if re.search(p, t):
                    return intent, 0.9
        return "general", 0.5


class CallFlowEngine:
    @staticmethod
    async def get_flow(company_id: str, flow_name: str = "default") -> dict:
        key = f"flow:{company_id}:{flow_name}"
        try:
            raw = await redis_client.get(key)
            if raw:
                return json.loads(raw)
        except Exception as e:
            logger.warning(f"[FlowEngine] Load error: {e}")
        return DEFAULT_FLOW

    @staticmethod
    async def save_flow(company_id: str, flow_name: str, flow: dict) -> None:
        await redis_client.set(f"flow:{company_id}:{flow_name}", json.dumps(flow), ex=FLOW_CACHE_TTL)

    @staticmethod
    async def get_state(call_id: str) -> dict:
        try:
            raw = await redis_client.get(f"flow:state:{call_id}")
            if raw:
                return json.loads(raw)
        except Exception:
            pass
        return {"current_state": "start", "collected": {}, "turn": 0}

    @staticmethod
    async def update_state(call_id: str, state: dict) -> None:
        await redis_client.set(f"flow:state:{call_id}", json.dumps(state), ex=7200)

    @staticmethod
    async def process_turn(
        call_id: str,
        company_id: str,
        user_text: str,
        company_config: dict,
    ) -> dict:
        intent, confidence = IntentClassifier.classify(user_text)
        call_state = await CallFlowEngine.get_state(call_id)
        call_state["turn"] += 1

        flow = await CallFlowEngine.get_flow(company_id, company_config.get("default_flow", "default"))
        states = flow.get("states", {})
        current = call_state["current_state"]

        # Intent override
        if intent == "escalate":
            current = "escalate"

        state_def  = states.get(current, states.get("listen", {"action": "llm"}))
        action     = state_def.get("action", "llm")
        next_state = state_def.get("next", current)

        call_state["current_state"] = next_state
        call_state["last_intent"]   = intent
        await CallFlowEngine.update_state(call_id, call_state)

        result = {"action": action, "intent": intent, "confidence": confidence, "turn": call_state["turn"]}
        if action == "ask":
            result["message"] = state_def.get("prompt", "How can I help?")
        elif action == "llm":
            name = company_config.get("name", "AI Assistant")
            tone = company_config.get("tone", "professional")
            goal = company_config.get("goal", "customer support")
            hint = INTENT_HINTS.get(intent, INTENT_HINTS["general"])
            result["prompt"] = (
                f"You are {name}, a {goal} agent. Tone: {tone}. {hint}\n"
                f"Max 2 sentences. One question at a time.\n\n"
                f"Customer: {user_text}\nAgent:"
            )
        elif action in ("transfer", "hangup"):
            result["message"] = state_def.get("message", "Thank you for calling.")

        return result
