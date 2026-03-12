import logging
import asyncio
from typing import Optional
from core.config import settings
# import aioredis

logger = logging.getLogger(__name__)

class ProfileLoader:
    """
    Loads customer profile from Redis/DB on inbound ring (<5ms latency).
    """
    def __init__(self):
        self.redis_url = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
        # self.redis = aioredis.from_url(self.redis_url)

    async def get_customer_profile(self, phone_number: str) -> Optional[dict]:
        """
        Fetches customer name, preferences, and last call context.
        """
        try:
            # Mocking Redis lookup
            # In production: profile_data = await self.redis.get(f"profile:{phone_number}")
            await asyncio.sleep(0.002) # Simulate <2ms Redis latency
            
            # Mock profile data
            profiles = {
                "+919876543210": {
                    "name": "Ramesh garu",
                    "language": "te-IN",
                    "last_issue": "EMI query",
                    "preferred_tone": "patient",
                    "is_premium": True
                }
            }
            
            return profiles.get(phone_number, {"name": "User", "language": "hi-IN"})
        except Exception as e:
            logger.error(f"Profile Loading Error: {e}")
            return None

profile_loader = ProfileLoader()
