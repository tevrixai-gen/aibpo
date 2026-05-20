# middleware/tenant_validation_middleware.py

import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
from app.services.cache_service import cache_service
from app.core.database import AsyncSessionLocal
from app.models.company import Company
from sqlalchemy.future import select
from jose import jwt, JWTError
from app.core.config import settings

class TenantValidationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        
        # FAANG Logic: Skip validation for public/infrastructure endpoints
        exempt_paths = [
            "/api/v1/auth",
            "/auth",  # Public auth endpoints
            "/api/v1/admin", # Super admin panel
            "/api/v1/dashboard/super-admin", # System dashboard
            "/api/v1/metrics", # System metrics
            "/metrics", # Prometheus metrics
            "/system-check",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/favicon.ico"
        ]
        
        if any(path.startswith(p) for p in exempt_paths) or path == "/":
            return await call_next(request)

        # FAANG UPGRADE: Primary source of truth is the JWT
        # This removes the need for X-Company-Id headers for authenticated users
        company_id_str = None
        tenant_id_str = None

        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.replace("Bearer ", "")
            try:
                # Note: We decode but don't fully verify here as that's handled by auth dependencies,
                # but we need the claims for context loading.
                payload = jwt.decode(
                    token, 
                    settings.JWT_SECRET_KEY, 
                    algorithms=[settings.ALGORITHM],
                    options={"verify_exp": False} # Expiration checked by security dependency
                )
                company_id_str = payload.get("company_id")
                tenant_id_str = payload.get("tenant_id") or company_id_str
            except JWTError:
                pass

        # Fallback to headers (mostly for backward compat or superadmin tools)
        if not company_id_str:
            company_id_str = request.headers.get("X-Company-Id")
        if not tenant_id_str:
            tenant_id_str = request.headers.get("X-Tenant-Id") or company_id_str

        if not company_id_str:
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "message": "Company context missing. Please provide a valid Bearer Token."
                }
            )

        try:
            company_id = uuid.UUID(company_id_str)
            # Use company_id as tenant_id if tenant_id is missing (standard SaaS behavior)
            tenant_id = uuid.UUID(tenant_id_str) if tenant_id_str else company_id
        except (ValueError, TypeError):
            return JSONResponse(
                status_code=400,
                content={"success": False, "message": "Invalid UUID format for company/tenant context"}
            )

        # REDIS-FIRST Context Loading (FAANG-level optimization)
        # We use the generic cache_service for middleware speed
        company_profile = await cache_service.get_company_profile(company_id)
        
        if not company_profile:
            # Fallback to DB and populate cache
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(Company).where(
                        Company.id == company_id, 
                        Company.is_active == True
                    )
                )
                company = result.scalar_one_or_none()
                
                if not company:
                    return JSONResponse(
                        status_code=404,
                        content={"success": False, "message": "Company not found or inactive"}
                    )
                
                company_profile = {
                    "id": str(company.id),
                    "tenant_id": str(company.tenant_id),
                    "company_name": company.company_name,
                    "business_type": str(company.business_type.value) if hasattr(company.business_type, 'value') else str(company.business_type),
                    "subscription_plan": str(company.subscription_plan.value) if hasattr(company.subscription_plan, 'value') else str(company.subscription_plan),
                    "is_active": company.is_active,
                    "is_identity_locked": company.is_identity_locked
                }
                await cache_service.set_company_profile(company_id, company_profile)

        # Attach context to request state
        request.state.tenant_id = tenant_id
        request.state.company_id = company_id
        request.state.company_profile = company_profile
        
        return await call_next(request)