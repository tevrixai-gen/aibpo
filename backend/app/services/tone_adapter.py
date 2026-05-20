import logging

logger = logging.getLogger(__name__)

class ToneAdapter:
    @staticmethod
    def detect_user_mood(user_text: str) -> str:
        text_lower = user_text.lower()
        
        if any(word in text_lower for word in ["angry", "mad", "upset", "frustrated", "manager", "lawyer"]):
            return "calm and highly empathetic"
            
        if any(word in text_lower for word in ["urgent", "hurry", "quick", "fast", "emergency"]):
            return "fast, concise, and direct"
            
        if any(word in text_lower for word in ["confused", "help", "explain", "how"]):
            return "patient, clear, and step-by-step"
            
        return "professional and friendly"
        
    @staticmethod
    def inject_tone_prompt(base_prompt: str, user_text: str) -> str:
        current_tone = ToneAdapter.detect_user_mood(user_text)
        logger.debug(f"Adjusted speaking tone to: {current_tone}")
        
        return f"{base_prompt}\n\nCRITICAL INSTRUCTION: Based on the user's current input, you MUST adopt a {current_tone} tone in your response. Do not use filler words."
