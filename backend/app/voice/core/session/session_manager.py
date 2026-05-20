import logging

logger = logging.getLogger(__name__)

class CallSession:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.partial_text = ""
        self.intent = None
        self.llm_active = False
        self.interrupted = False
        self.stream_sid = None
        logger.info(f"🆕 [Session] Created session: {session_id}")

    def update_text(self, text: str):
        self.partial_text += " " + text
        self.partial_text = self.partial_text.strip()

    def reset(self):
        logger.info(f"🔄 [Session] Resetting session: {self.session_id}")
        self.partial_text = ""
        self.intent = None
        self.llm_active = False
        self.interrupted = False
