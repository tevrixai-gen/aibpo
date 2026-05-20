import logging
from typing import List

logger = logging.getLogger(__name__)

class CoachingService:
    """
    Auto Call Coaching: Real-time AI assist during live calls.
    Suggests next lines, warns about mistakes, and improves tone + conversion (<100ms).
    """

    @staticmethod
    def generate_coaching(text: str, sentiment: str, intent: str) -> List[str]:
        suggestions = []
        text_lower = text.lower()

        if sentiment == "negative":
            suggestions.append("Acknowledge concern politely and calmly.")

        if "price" in text_lower or "expensive" in text_lower or "cost" in text_lower:
            suggestions.append("Explain the underlying value and ROI before discussing the exact price.")

        if intent == "loan" or "loan" in text_lower:
            suggestions.append("Mention our flexible EMI options and low interest rates.")

        if "angry" in sentiment:
            suggestions.append("Switch to a de-escalation tone immediately. Do not interrupt.")

        return suggestions
