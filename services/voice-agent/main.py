# main.py — Tevrix AI Voice Agent
# Stack: VideoSDK Agents SDK | Gemini Realtime (speech-to-speech) | Twilio SIP

import asyncio
import os
import traceback
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logging.getLogger("vsaiortc").setLevel(logging.WARNING)  # mute RTP packet spam

from videosdk.agents import (
    Agent,
    AgentSession,
    RealTimePipeline,
    JobContext,
    RoomOptions,
    WorkerJob,
    Options,
    function_tool,
)
from videosdk.plugins.google import GeminiRealtime, GeminiLiveConfig

load_dotenv()


# ─────────────────────────────────────────
# Tevrix AI Agent
# ─────────────────────────────────────────
class TevrixAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions=(
                "You are Tevrix, a helpful and professional AI customer care agent for Panshul Sharma. "
                "Listen carefully to the caller, understand their issue, and provide "
                "clear and empathetic responses. Keep your answers concise and friendly. "
                "If you cannot resolve the issue, offer to escalate to a human agent."
            )
        )

    async def on_enter(self) -> None:
        await self.session.say(
            "Hello! This is Panshul Sharma's AI assistant. How can we help you today?"
        )

    async def on_exit(self) -> None:
        await self.session.say("Goodbye! Have a great day.")

    @function_tool
    async def escalate_to_human(self, reason: str) -> str:
        """
        Escalate the call to a human agent when the issue cannot be resolved by AI.
        Args:
            reason: A short description of why escalation is needed.
        """
        print(f"[Tevrix] Escalating — Reason: {reason}")
        return "I'm connecting you to one of our human agents now. Please hold for a moment."

    @function_tool
    async def lookup_customer(self, phone_number: str) -> str:
        """
        Look up a customer record by phone number.
        Args:
            phone_number: The caller's phone number.
        """
        print(f"[Tevrix] Looking up customer: {phone_number}")
        return f"Customer record found for {phone_number}. No open tickets."


# ─────────────────────────────────────────
# Session entrypoint — runs for every call
# ─────────────────────────────────────────
async def start_session(context: JobContext):
    print(f"[Tevrix] New call received. Room: {context.room_options.room_id}")

    model = GeminiRealtime(
        model="gemini-2.5-flash-native-audio-preview-12-2025",
        api_key=os.getenv("GEMINI_API_KEY"),
        config=GeminiLiveConfig(
            voice="Leda",
            response_modalities=["AUDIO"],
        ),
    )

    pipeline = RealTimePipeline(model=model)
    session = AgentSession(agent=TevrixAgent(), pipeline=pipeline)

    # Bypass the SIP delay heuristic so on_enter fires immediately on connect
    session._should_delay_for_sip_user = lambda: False

    try:
        await context.connect()
        await session.start()
        await asyncio.Event().wait()   # keep alive until the call ends
    finally:
        await session.close()
        await context.shutdown()


# ─────────────────────────────────────────
# Worker — registers with VideoSDK and waits for calls
# ─────────────────────────────────────────
def make_context() -> JobContext:
    return JobContext(room_options=RoomOptions())


if __name__ == "__main__":
    print("[Tevrix] Starting worker and registering with VideoSDK...")
    try:
        options = Options(
            agent_id="TevrixAgent",
            auth_token=os.getenv("VIDEOSDK_AUTH_TOKEN"),
            register=True,
            max_processes=10,
            host="localhost",
            port=8081,
        )
        job = WorkerJob(entrypoint=start_session, jobctx=make_context, options=options)
        job.start()
    except Exception:
        traceback.print_exc()

