from fastapi import FastAPI, HTTPException, Query
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Compliance Service")

@app.get("/check-dnd/{phone_number}")
async def check_dnd(phone_number: str):
    # Mocking DND check logic
    # In production, check against TRAI NDNC registry
    is_dnd = False
    if phone_number.endswith("000"): # Example rule
        is_dnd = True
    
    return {"phone_number": phone_number, "is_dnd": is_dnd, "status": "allowed" if not is_dnd else "blocked"}

@app.post("/record-consent")
async def record_consent(phone_number: str, consent_type: str = "voice_call"):
    # Mocking consent recording
    # Save to PostgreSQL with timestamp
    return {"status": "success", "message": f"Consent recorded for {phone_number}"}

@app.get("/health")
async def health():
    return {"status": "compliance_ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
