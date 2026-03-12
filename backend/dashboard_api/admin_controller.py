from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Admin Dashboard API")

class Company(BaseModel):
    id: str
    name: str
    tenant_id: str
    status: str = "active"

class UsageStats(BaseModel):
    company_id: str
    total_calls: int
    total_duration_sec: int
    cost_estimate: float

@app.get("/companies", response_model=List[Company])
async def list_companies():
    # Mocking company retrieval
    return [
        {"id": "1", "name": "Airtel", "tenant_id": "ten_001", "status": "active"},
        {"id": "2", "name": "Jio", "tenant_id": "ten_002", "status": "active"}
    ]

@app.post("/companies")
async def register_company(company: Company):
    # Mocking company registration
    logger.info(f"Registered new company: {company.name}")
    return {"status": "success", "company_id": company.id}

@app.get("/usage/{company_id}", response_model=UsageStats)
async def get_usage_stats(company_id: str):
    # Mocking usage stats calculation
    return {
        "company_id": company_id,
        "total_calls": 12500,
        "total_duration_sec": 450000,
        "cost_estimate": 7125.0
    }

@app.get("/health")
async def health():
    return {"status": "dashboard_api_ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)
