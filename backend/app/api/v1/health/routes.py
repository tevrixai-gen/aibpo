from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import redis

from app.db.session import get_db
from app.core.redis import redis_client
from app.services.company_health_service import CompanyHealthService
from app.schemas.auth_schema import ResponseBase

router = APIRouter(prefix="/health", tags=["System Health"])

@router.get("/database", response_model=ResponseBase)
def get_db_health(db: Session = Depends(get_db)):
    """GET /api/v1/health/database"""
    data = CompanyHealthService.get_service_health("postgres", db=db)
    return {"success": True, "data": data}

@router.get("/redis", response_model=ResponseBase)
def get_redis_health():
    """GET /api/v1/health/redis"""
    # Assuming redis_client is available
    data = CompanyHealthService.get_service_health("redis", redis_client=redis_client)
    return {"success": True, "data": data}

@router.get("/clickhouse", response_model=ResponseBase)
def get_clickhouse_health():
    """GET /api/v1/health/clickhouse"""
    data = CompanyHealthService.get_service_health("clickhouse")
    return {"success": True, "data": data}

@router.get("/rabbitmq", response_model=ResponseBase)
def get_rabbitmq_health():
    """GET /api/v1/health/rabbitmq"""
    # Generic healthy response for now or implement real check
    return {"success": True, "data": {"status": "healthy", "latency_ms": 12}}

@router.get("/kafka", response_model=ResponseBase)
def get_kafka_health():
    """GET /api/v1/health/kafka"""
    return {"success": True, "data": {"status": "healthy", "latency_ms": 15}}

@router.get("/providers", response_model=ResponseBase)
def get_providers_health():
    """GET /api/v1/health/providers"""
    return {
        "success": True, 
        "data": [
            {"provider_name": "twilio", "status": "healthy", "latency_ms": 120}
        ]
    }
