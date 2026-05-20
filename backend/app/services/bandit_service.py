# app/services/bandit_service.py
import math
import logging
import random
from typing import Dict, List, Any
from app.redis.manager import redis_manager

logger = logging.getLogger(__name__)

class BanditService:
    """
    FAANG: Multi-armed bandit for real-time policy/prompt/model optimization.
    Uses UCB (Upper Confidence Bound) to balance exploration and exploitation.
    """
    
    def __init__(self, experiment_name: str):
        self.redis = redis_manager.get_async_cache_client()
        self.prefix = f"bandit:{experiment_name}"

    async def choose_arm(self, arms: List[str]) -> str:
        """
        Choose which variant (arm) to use based on historical performance.
        """
        total_pulls = 0
        arm_pulls = {}
        arm_values = {}
        
        for arm in arms:
            # Fetch pulls and values from Redis
            pulls = await self.redis.get(f"{self.prefix}:{arm}:pulls")
            value = await self.redis.get(f"{self.prefix}:{arm}:value")
            
            p = int(pulls) if pulls else 0
            v = float(value) if value else 0.5 # Default middle score
            
            arm_pulls[arm] = p
            arm_values[arm] = v
            total_pulls += p

        # If any arm hasn't been pulled yet, pick it to explore
        for arm in arms:
            if arm_pulls[arm] == 0:
                return arm

        # UCB Calculation
        best_arm = arms[0]
        max_upper_bound = 0
        
        for arm in arms:
            # UCB Formula: value + sqrt(2 * log(total_pulls) / arm_pulls)
            confidence_interval = math.sqrt((2 * math.log(total_pulls)) / arm_pulls[arm])
            upper_bound = arm_values[arm] + confidence_interval
            
            if upper_bound > max_upper_bound:
                max_upper_bound = upper_bound
                best_arm = arm
                
        return best_arm

    async def update_reward(self, arm: str, reward: float):
        """
        Update historical value of an arm based on feedback (0-1).
        Incremental average: Q_n+1 = Q_n + (R_n+1 - Q_n) / n+1
        """
        pulls_key = f"{self.prefix}:{arm}:pulls"
        value_key = f"{self.prefix}:{arm}:value"
        
        n = await self.redis.incr(pulls_key)
        q = await self.redis.get(value_key)
        q = float(q) if q else 0.5
        
        new_q = q + (reward - q) / n
        await self.redis.set(value_key, str(new_q))
        
        logger.info(f"Bandit Update: Arm {arm} now at value {new_q:.4f} after {n} pulls")

# Generic instances for common experiments
prompt_bandit = BanditService("prompts")
model_bandit = BanditService("models")
rag_bandit = BanditService("rag_strategy")
