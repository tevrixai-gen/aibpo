# middleware/kill_switch_middleware.py

from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

from app.redis.manager import RedisManager


class KillSwitchMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        company_id = request.headers.get("X-Company-Id")

        if company_id:
            redis_client = RedisManager.get_cache_client()
            key = f"company:{company_id}:kill_switch"

            if redis_client.exists(key):
                return JSONResponse(
                    status_code=403,
                    content={
                        "success": False,
                        "message": "Company traffic disabled"
                    }
                )

        return await call_next(request)