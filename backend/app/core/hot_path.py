import logging

logger = logging.getLogger(__name__)

class HotPathOptimizer:
    @staticmethod
    def is_simple(text: str) -> bool:
        """
        If the transcript is trivial, bypass the massive LLM.
        """
        return len(text.strip()) < 10

    @staticmethod
    def get_quick_response(text: str) -> str:
        text_lower = text.lower().strip()
        if text_lower in ["yes", "yeah", "yep"]:
            return "Great, I've noted that."
        if text_lower in ["no", "nope"]:
            return "Okay, no problem."
        if text_lower in ["hello", "hi"]:
            return "Hello! I am still here."
        
        return "I heard you, please go on."
