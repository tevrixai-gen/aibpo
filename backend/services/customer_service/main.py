from fastapi import FastAPI, HTTPException, Query
from services.customer_service.profile_loader import profile_loader
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Customer Service")

@app.get("/profile/{phone_number}")
async def get_profile(phone_number: str):
    profile = await profile_loader.get_customer_profile(phone_number)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@app.get("/preferences/{customer_id}")
async def get_preferences(customer_id: str):
    # Mocking preferences logic
    # In production, fetch from Redis/PostgreSQL
    return {
        "customer_id": customer_id,
        "language": "hi-IN",
        "tone": "warm",
        "last_call_status": "resolved"
    }

@app.get("/health")
async def health():
    return {"status": "customer_ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
