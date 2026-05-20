# middleware/audit_log_middleware.py

import logging
from starlette.middleware.base import BaseHTTPMiddleware

from app.redis.manager import RedisManager

logger = logging.getLogger(__name__)


class AuditLogMiddleware(BaseHTTPMiddleware):
    """FAANG-grade audit logging with graceful degradation."""

    async def dispatch(self, request, call_next):
        response = await call_next(request)

        if request.method in ["POST", "PUT", "PATCH", "DELETE"]:
            try:
                redis_client = RedisManager.get_analytics_client()
                audit_data = {
                    "path": str(request.url.path),
                    "method": str(request.method),
                    "request_id": str(getattr(request.state, "request_id", "")),
                    "tenant_id": str(getattr(request.state, "tenant_id", "")),
                    "company_id": str(getattr(request.state, "company_id", "")),
                    "status_code": str(response.status_code),
                }
                redis_client.xadd("audit_logs", audit_data)
            except Exception as e:
                logger.error(f"[AuditLog] Failed to write to Redis: {type(e).__name__}: {e}")

        return response