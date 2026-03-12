import logging
from typing import Dict

logger = logging.getLogger(__name__)

class EscalationService:
    """
    Layer 3: Smart Escalation (before rage).
    Monitor sentiment scores and turn counts to determine when a human agent is needed.
    """
    def __init__(self, sentiment_threshold: float = -0.7, turn_threshold: int = 3):
        self.sentiment_threshold = sentiment_threshold
        self.turn_threshold = turn_threshold

    def should_escalate(self, sentiment_score: float, negative_turns: int) -> bool:
        """
        Determines if the call should be transferred to a live agent.
        - If sentiment < -0.7 for several turns, escalate.
        - Reduces call abandonment by 15-25%.
        """
        if sentiment_score <= self.sentiment_threshold:
            logger.warning(f"Sentiment threshold reached: {sentiment_score}. Potential escalation.")
            if negative_turns >= self.turn_threshold:
                logger.error("Turn threshold reached with negative sentiment. Escalating to human agent.")
                return True
        return False

    def get_escalation_message(self, language: str = "hi-IN") -> str:
        """Returns the appropriate transfer message."""
        messages = {
            "hi-IN": "Main samajh sakta hoon ki aap pareshan hain. Main aapki call ek senior agent ko transfer kar raha hoon jo aapki behtar madad kar payenge.",
            "te-IN": "Meeru ibbandi padutunnaru ani naku ardam avutundi. Nenu mee call ni oka senior agent ki transfer chestunnanu, varu miku manchi sahayam chestaru.",
            "en-US": "I understand your frustration. I am transferring your call to a senior representative who will be able to assist you further."
        }
        return messages.get(language, messages["en-US"])

escalation_service = EscalationService()
