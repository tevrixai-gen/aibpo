import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class SalesPitchService:
    """
    AI Sales Optimization: Best Pitch Engine.
    Recommends the best product, pitch, and timing based on intent and user profile.
    """

    @staticmethod
    def recommend_pitch(intent: str, user_profile: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        income = user_profile.get("income", 0)
        
        if intent == "loan":
            if income > 100000:
                return {
                    "product": "premium home loan",
                    "pitch": "With your profile, we can offer our premium zero-processing-fee home loan.",
                    "conversion_probability": 0.88
                }
            return {
                "product": "home loan",
                "pitch": "You can start with low EMI and flexible tenure to match your income.",
                "conversion_probability": 0.82
            }
            
        if intent == "credit_card":
            return {
                "product": "rewards credit card",
                "pitch": "Since you are looking for a card, our rewards card offers 5% cashback on all dining.",
                "conversion_probability": 0.75
            }
            
        return None
