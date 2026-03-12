from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import logging
from core.config import settings
from gateway.auth_middleware import verify_jwt
from gateway.rate_limiter import rate_limiter
from infrastructure.database.mysql_client import mysql_client

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - API Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (including OPTIONS)
    allow_headers=["*"],
)

SERVICES = {
    "auth": "http://localhost:8002",
    "call": "http://localhost:8001",
    "customer": "http://localhost:8003",
    "analytics": "http://localhost:8004",
    "compliance": "http://localhost:8006",
}

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
async def gateway_router(service: str, path: str, request: Request):
    if request.method == "OPTIONS":
        return Response()
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")
    
    # 1. Apply Security: Skip for public endpoints
    if not (service == "auth" and path in ["login", "register", "health"]):
        await verify_jwt(request)
    
    # 2. Apply Rate Limiting
    identifier = request.state.user["sub"] if hasattr(request.state, "user") else request.client.host
    await rate_limiter.check_rate_limit(identifier)

    # 3. Proxy Request
    target_url = f"{SERVICES[service]}/{path}"
    
    async with httpx.AsyncClient() as client:
        method = request.method
        content = await request.body()
        headers = dict(request.headers)
        headers.pop("host", None)
        
        try:
            response = await client.request(
                method,
                target_url,
                content=content,
                headers=headers,
                params=request.query_params
            )
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.RequestError as e:
            logger.error(f"Gateway Upstream Error: {e}")
            raise HTTPException(status_code=502, detail="Upstream service unavailable")

@app.get("/health")
async def health():
    return {"status": "gateway_secure_ok"}

@app.get("/db-status")
async def db_status():
    success, message = await mysql_client.check_connection()
    return {
        "connected": success,
        "message": message,
        "database": settings.DB_NAME,
        "host": settings.DB_HOST
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
