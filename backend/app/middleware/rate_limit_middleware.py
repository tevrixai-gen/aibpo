# middleware/rate_limit_middleware.py

import logging
import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

from app.redis.manager import RedisManager

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """FAANG-grade rate limiting with graceful degradation."""

    async def dispatch(self, request, call_next):
        try:
            redis_client = RedisManager.get_rate_limit_client()
            client_ip = request.client.host if request.client else "unknown"
            key = f"rate_limit:{client_ip}"

            try:
                current = redis_client.get(key)
                if current and int(current) > 100:
                    logger.warning(f"[RateLimit] IP {client_ip} exceeded 100 requests/min")
                    return JSONResponse(
                        status_code=429,
                        content={
                            "success": False,
                            "message": "Rate limit exceeded. Retry after 60 seconds."
                        }
                    )

                pipeline = redis_client.pipeline()
                pipeline.incr(key)
                pipeline.expire(key, 60)
                pipeline.execute()
            except Exception as redis_error:
                logger.error(f"[RateLimit] Redis unavailable: {redis_error}. Allowing request.")

        except Exception as e:
            logger.error(f"[RateLimit] Unexpected error: {e}")

        return await call_next(request)

from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse


class CompanyLimitMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        company_id = getattr(request.state, "company_id", None)

        if not company_id:
            return await call_next(request)

        current_usage = 100
        allowed_usage = 1000

        if current_usage >= allowed_usage:
            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "message": "Company monthly limit exceeded"
                }
            )

        return await call_next(request)