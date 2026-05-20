# app/api/v1/metrics/routes.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.prometheus_service import PrometheusService

router = APIRouter(prefix="/api/v1/metrics", tags=["Metrics"])

@router.get("")
def get_metrics(db: Session = Depends(get_db)):
    return {
        "success": True,
        "data": PrometheusService.collect_metrics(db)
    }