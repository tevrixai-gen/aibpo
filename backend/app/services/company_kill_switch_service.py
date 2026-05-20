# services/company_kill_switch_service.py

from uuid import UUID
from typing import Dict, Any, Optional
from redis import Redis


class CompanyKillSwitchService:

    @staticmethod
    def enable(redis_client: Redis, company_id: UUID, reason: str):
        key = f"company:{company_id}:kill_switch"
        redis_client.set(key, reason)

    @staticmethod
    def disable(redis_client: Redis, company_id: UUID):
        key = f"company:{company_id}:kill_switch"
        redis_client.delete(key)

    @staticmethod
    def is_enabled(redis_client: Redis, company_id: UUID) -> bool:
        key = f"company:{company_id}:kill_switch"
        return redis_client.exists(key)

    @staticmethod
    def get_status(redis_client: Redis, company_id: UUID) -> Dict[str, Any]:
        """
        Step 38: Check Kill Switch Status.
        """
        key = f"company:{company_id}:kill_switch"
        reason = redis_client.get(key)
        return {
            "enabled": True if reason else False,
            "reason": reason if reason else None
        }