import logging

logger = logging.getLogger(__name__)

class AdaptiveAIRouter:
    """
    Cost-Optimized Hybrid Model Router.
    “Smart routing beats powerful models.”
    """
    
    @staticmethod
    def get_intent_and_complexity(query: str):
        # In production, this would use the local ONNX DistilBERT model.
        # e.g., result = classifier(query)
        # For implementation logic, we mock the output.
        query_lower = query.lower()
        
        # Phi-3 (Local GPU) for very simple things
        if len(query.split()) <= 3 or query_lower in ["hello", "yes", "no", "hi", "bye"]:
            return "simple"
            
        # GPT-4o for critical/angry
        if any(word in query_lower for word in ["lawyer", "sue", "manager", "refund", "supervisor"]):
            return "critical"
            
        # Llama 70B for highly complex
        if len(query.split()) > 40:
            return "complex"
            
        return "medium"

    @staticmethod
    def route_query(query: str, user_value: str = "standard") -> str:
        """
        Dynamically select the model based on query complexity and user value.
        """
        category = AdaptiveAIRouter.get_intent_and_complexity(query)
        
        if category == "simple":
            logger.info("Routing to Local Phi-3-Mini (Simple/Cheap)")
            return "phi-3-mini"
            
        if category == "critical" or user_value == "vip":
            logger.info("Routing to GPT-4o (Critical/VIP)")
            return "gpt-4o"
            
        if category == "complex":
            logger.info("Routing to Groq Llama-3-70B (Complex reasoning)")
            return "llama-3-70b"
            
        # Default core engine
        logger.info("Routing to Groq Llama-3-8B (Default Fast Engine)")
        return "llama-3-8b"
