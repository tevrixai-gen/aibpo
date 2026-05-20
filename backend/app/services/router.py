# services/router.py

from app.core.config import settings

def select_model(user_input: str) -> str:
    """
    FAANG-level Model Router.
    Routes to higher-capability models based on input complexity or sentiment.
    """
    input_lower = user_input.lower()
    
    # 1. Route based on complexity/length
    if len(user_input) > 150:
        return settings.OPENAI_FALLBACK_MODEL # Use gpt-4o for complex queries
        
    # 2. Route based on sentiment/urgency keywords
    priority_keywords = ["angry", "upset", "cancel", "supervisor", "complain", "legal"]
    if any(word in input_lower for word in priority_keywords):
        return settings.OPENAI_FALLBACK_MODEL
        
    # Default to fast/cheap model
    return settings.OPENAI_MODEL
