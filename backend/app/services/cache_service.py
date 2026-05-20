import json
import uuid
from typing import Any, Optional, Dict
from app.redis.manager import redis_manager
from app.core.config import settings

class CacheService:
    def __init__(self):
        self.cache = redis_manager.get_cache_client()
        self.live_state = redis_manager.get_live_call_client()
        self.version = "v1"

    def _get_company_key(self, company_id: uuid.UUID, resource: str) -> str:
        return f"company:{str(company_id)}:{resource}:{self.version}"

    async def get_company_profile(self, company_id: uuid.UUID) -> Optional[Dict]:
        key = self._get_company_key(company_id, "profile")
        data = self.cache.get(key)
        return json.loads(data) if data else None

    async def set_company_profile(self, company_id: uuid.UUID, profile_data: Dict):
        key = self._get_company_key(company_id, "profile")
        self.cache.setex(
            key, 
            settings.CACHE_TTL_SECONDS, # 1 hour default
            json.dumps(profile_data)
        )

    async def get_company_settings(self, company_id: uuid.UUID) -> Optional[Dict]:
        key = self._get_company_key(company_id, "settings")
        data = self.cache.get(key)
        return json.loads(data) if data else None

    async def set_company_settings(self, company_id: uuid.UUID, settings_data: Dict):
        key = self._get_company_key(company_id, "settings")
        self.cache.setex(key, 3600, json.dumps(settings_data))

    async def get_working_hours(self, company_id: uuid.UUID) -> Optional[Dict]:
        key = self._get_company_key(company_id, "working_hours")
        data = self.cache.get(key)
        return json.loads(data) if data else None

    async def set_working_hours(self, company_id: uuid.UUID, working_hours_data: Dict):
        key = self._get_company_key(company_id, "working_hours")
        self.cache.setex(key, 21600, json.dumps(working_hours_data)) # 6 hours TTL

    async def get_voice_settings(self, company_id: uuid.UUID) -> Optional[Dict]:
        key = self._get_company_key(company_id, "voice_settings")
        data = self.cache.get(key)
        return json.loads(data) if data else None

    async def set_voice_settings(self, company_id: uuid.UUID, voice_data: Dict):
        key = self._get_company_key(company_id, "voice_settings")
        self.cache.setex(key, 3600, json.dumps(voice_data))

    async def clear_company_cache(self, company_id: uuid.UUID):
        resources = ["profile", "settings", "working_hours", "voice_settings", "languages", "subscription"]
        keys = [self._get_company_key(company_id, res) for res in resources]
        self.cache.delete(*keys)

    # Idempotency handling
    async def set_idempotency_key(self, company_id: uuid.UUID, request_id: str, payload: Dict, ttl: int = 3600):
        key = f"idempotency:{str(company_id)}:{request_id}"
        self.cache.setex(key, ttl, json.dumps(payload))

    async def get_idempotency_key(self, company_id: uuid.UUID, request_id: str) -> Optional[Dict]:
        key = f"idempotency:{str(company_id)}:{request_id}"
        data = self.cache.get(key)
        return json.loads(data) if data else None

    # Global System Telemetry (FAANG-level optimization)
    async def get_system_metrics(self) -> Optional[Dict]:
        data = self.cache.get("system:global:metrics")
        return json.loads(data) if data else None

    async def set_system_metrics(self, metrics: Dict):
        # 5 second TTL for high-frequency dashboard polling
        self.cache.setex("system:global:metrics", 5, json.dumps(metrics))

cache_service = CacheService()
