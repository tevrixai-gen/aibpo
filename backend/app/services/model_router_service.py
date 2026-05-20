# app/services/model_router_service.py
import logging
from typing import Dict, Any
from app.redis.manager import redis_manager
from app.services.bandit_service import model_bandit

logger = logging.getLogger(__name__)

class ModelRouterService:
    """
    FAANG: Dynamically routes queries to the most cost-effective/performant model.
    Uses Bandit for exploration/exploitation and tracks performance metrics.
    """
    
    @staticmethod
    async def select_model(query: str, available_models: list = None) -> str:
        if not available_models:
            available_models = ["gpt-4o-mini", "gpt-4o"]
            
        # Use model bandit to pick the best model for this query context
        # (Simplified: picking best overall based on recent rewards)
        model = await model_bandit.choose_arm(available_models)
        logger.info(f"Model Routing: Selected {model} for query.")
        return model

    @staticmethod
    async def update_performance(model: str, score: float):
        """
        Updates the bandit reward for a model.
        Score should represent a mix of quality, latency, and cost.
        """
        await model_bandit.update_reward(model, score)

model_router = ModelRouterService()
