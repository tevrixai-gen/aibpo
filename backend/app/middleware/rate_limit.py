from app.redis.redis_client import redis_client
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Simply get client IP or use a custom header
        ip = request.client.host if request.client else "unknown"
        key = f"rate:{ip}"

        count = await redis_client.incr(key)

        if count == 1:
            await redis_client.expire(key, 60)

        if count > 100:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})

        response = await call_next(request)
        return response
