import logging
from typing import Dict, Any
# import onnxruntime as ort
import numpy as np

logger = logging.getLogger(__name__)

class IntentRouter:
    """
    INT8 Quantized local intent model (1.5B or smaller) for <50ms classification.
    """
    def __init__(self, model_path: str = "ai_models/intent_model.onnx"):
        self.model_path = model_path
        # self.session = ort.InferenceSession(self.model_path)
        self.intents = [
            "emi_query", 
            "payment_issue", 
            "customer_service", 
            "callback_request", 
            "angry_customer",
            "general_query"
        ]

    async def classify_intent(self, transcript: str) -> Dict[str, Any]:
        """
        Classifies the transcript into one of the predefined intents.
        """
        # Mocking intent classification
        lowered = transcript.lower()
        intent = "general_query"
        confidence = 0.95

        if "emi" in lowered:
            intent = "emi_query"
        elif "payment" in lowered or "paid" in lowered:
            intent = "payment_issue"
        elif "angry" in lowered or "bad" in lowered or "frustrated" in lowered:
            intent = "angry_customer"
        elif "call" in lowered and "back" in lowered:
            intent = "callback_request"
        
        return {
            "intent": intent,
            "confidence": confidence,
            "transcript": transcript
        }

intent_router = IntentRouter()
