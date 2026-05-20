import random
import asyncio
import logging

logger = logging.getLogger(__name__)

class ChaosMonkey:
    ENABLED = False # Controlled via env vars / feature flags
    
    @staticmethod
    async def inject_fault(probability: float = 0.05):
        if not ChaosMonkey.ENABLED:
            return
            
        rand = random.random()
        if rand < probability:
            logger.warning("CHAOS MONKEY: Injecting simulated failure")
            raise Exception("ChaosMonkey Simulated System Failure")
            
        if rand < (probability * 2):
            logger.warning("CHAOS MONKEY: Injecting simulated latency (2s)")
            await asyncio.sleep(2)
