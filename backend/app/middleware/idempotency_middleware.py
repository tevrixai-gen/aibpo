# middleware/idempotency_middleware.py

import json
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response
from app.services.cache_service import cache_service
from fastapi.responses import JSONResponse

class IdempotencyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Only apply to mutation methods
        if request.method not in ["POST", "PUT", "PATCH"]:
            return await call_next(request)

        idempotency_key = request.headers.get("Idempotency-Key")
        if not idempotency_key:
            return await call_next(request)

        # Check if we have a cached response for this key
        # Key is scoped to company if available, or just global key
        company_id = getattr(request.state, "company_id", "global")
        cache_key = f"idempotency:{company_id}:{idempotency_key}"
        
        cached_response = await cache_service.get(cache_key)
        if cached_response:
            data = json.loads(cached_response)
            return JSONResponse(
                status_code=data["status_code"],
                content=data["content"],
                headers={"X-Idempotent-Replay": "true"}
            )

        # Proceed with request
        response = await call_next(request)

        # Cache successful or client-error responses (not 5xx)
        if response.status_code < 500:
            # We need to capture the response body
            response_body = b""
            async for chunk in response.body_iterator:
                response_body += chunk

            try:
                content = json.loads(response_body)
                cache_data = {
                    "status_code": response.status_code,
                    "content": content
                }
                # Cache for 24 hours (FAANG standard)
                await cache_service.set(cache_key, json.dumps(cache_data), expire=86400)
            except:
                pass

            return Response(
                content=response_body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type
            )

        return response