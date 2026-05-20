# middleware/company_context_middleware.py

import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from uuid import UUID

from app.redis.manager import RedisManager
from app.services.company_service import CompanyService
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


class CompanyContextMiddleware(BaseHTTPMiddleware):
    """FAANG-grade company context with proper error handling."""

    async def dispatch(self, request: Request, call_next):
        company_id_str = request.headers.get("X-Company-Id")
        request.state.company_context = None

        if company_id_str:
            db = None
            try:
                db = SessionLocal()
                redis_cache = RedisManager.get_cache_client()

                company_id = UUID(company_id_str)
                company_context = CompanyService.get_complete_context(
                    db=db,
                    redis_client=redis_cache,
                    company_id=company_id
                )
                request.state.company_context = company_context
            except ValueError:
                logger.warning(f"[CompanyContext] Invalid UUID format: {company_id_str}")
            except Exception as e:
                logger.error(f"[CompanyContext] Error loading context: {type(e).__name__}: {e}")
            finally:
                if db:
                    db.close()

        response = await call_next(request)
        return response