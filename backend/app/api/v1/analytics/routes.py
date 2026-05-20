from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.db.session import get_db
from app.services.analytics_service import AnalyticsService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.analytics.schemas import CallAnalyticsResponse

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/calls", response_model=ResponseBase)
def get_calls_analytics(company_id: Optional[str] = None):
    """GET /api/v1/analytics/calls"""
    data = AnalyticsService.get_call_analytics(company_id)
    return {"success": True, "data": data}

@router.get("/providers", response_model=ResponseBase)
def get_providers_analytics():
    """GET /api/v1/analytics/providers"""
    data = AnalyticsService.get_provider_analytics()
    return {"success": True, "data": data}

@router.get("/costs", response_model=ResponseBase)
def get_costs_analytics(company_id: str = Query(...)):
    """GET /api/v1/analytics/costs"""
    data = AnalyticsService.get_cost_analytics(company_id)
    return {"success": True, "data": data}

@router.get("/concurrency", response_model=ResponseBase)
def get_concurrency_analytics(company_id: str = Query(...)):
    """GET /api/v1/analytics/concurrency"""
    data = AnalyticsService.get_concurrency_analytics(company_id)
    return {"success": True, "data": data}

@router.get("/usage", response_model=ResponseBase)
def get_usage_analytics(company_id: str = Query(...)):
    """GET /api/v1/analytics/usage"""
    data = AnalyticsService.get_usage_analytics(company_id)
    return {"success": True, "data": data}

@router.get("/failures", response_model=ResponseBase)
def get_failures_analytics(company_id: str = Query(...)):
    """GET /api/v1/analytics/failures"""
    return {"success": True, "data": {"total_failures": 12, "failure_rate": 0.08}}

@router.post("/token-usage", response_model=ResponseBase)
def track_token_usage(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/analytics/token-usage"""
    from app.models.ai_token_usage import AITokenUsage
    
    # Input tokens
    input_usage = AITokenUsage(
        company_id=payload["company_id"],
        call_id=payload.get("call_id"),
        model_name=payload.get("model_name", "gpt-4o-mini"),
        token_type="input",
        token_count=payload.get("input_tokens", 0),
        estimated_cost=payload.get("estimated_cost", 0)
    )
    db.add(input_usage)
    
    # Output tokens
    output_usage = AITokenUsage(
        company_id=payload["company_id"],
        call_id=payload.get("call_id"),
        model_name=payload.get("model_name", "gpt-4o-mini"),
        token_type="output",
        token_count=payload.get("output_tokens", 0),
        estimated_cost=0
    )
    db.add(output_usage)
    db.commit()

    return {"success": True, "message": "Token usage tracked successfully"}

@router.post("/model-log", response_model=ResponseBase)
def save_model_log(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/analytics/model-log"""
    from app.models.ai_model_log import AIModelLog
    
    log = AIModelLog(
        call_id=payload.get("call_id"),
        company_id=payload.get("company_id"),
        model_name=payload.get("model_name", "gpt-4o-mini"),
        model_type=payload.get("model_type", "llm"),
        input_tokens=payload.get("input_tokens", 0),
        output_tokens=payload.get("output_tokens", 0),
        latency_ms=payload.get("latency_ms", 0),
        success=payload.get("success", True)
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return {
        "success": True,
        "message": "Model log saved successfully",
        "data": {"log_id": str(log.id)}
    }
