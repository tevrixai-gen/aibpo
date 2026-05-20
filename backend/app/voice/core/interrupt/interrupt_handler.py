import logging

logger = logging.getLogger(__name__)

class InterruptHandler:
    def __init__(self):
        # Common interrupt triggers
        self.triggers = ["wait", "stop", "no", "listen", "hold on", "quiet"]

    def detect_interrupt(self, text: str) -> bool:
        """
        Detects if the user wants to interrupt the AI.
        In a production system, this would be supplemented by VAD-based barge-in.
        """
        text_lower = text.lower()
        is_interrupted = any(trigger in text_lower for trigger in self.triggers)
        if is_interrupted:
            logger.info(f"🚨 [Interrupt] Detected interrupt in text: '{text}'")
        return is_interrupted

    def handle(self, session):
        """Sets the session state to interrupted."""
        session.interrupted = True
        session.llm_active = False
        logger.info(f"🛑 [Interrupt] Session {session.session_id} marked as interrupted")
