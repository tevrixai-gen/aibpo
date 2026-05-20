# api/v1/llm.py

import uuid
from fastapi import APIRouter, Request, HTTPException
from app.services.llm_worker import generate_response

router = APIRouter(prefix="/llm", tags=["LLM Engine"])

@router.post("/respond")
async def respond(payload: dict, request: Request):
    """
    FAANG-level Internal LLM Orchestration Endpoint.
    Used by the Voice/Telephony service to get agent responses.
    """
    trace_id = str(uuid.uuid4())
    
    # Validation
    required_fields = ["call_id", "agent", "input"]
    if not all(field in payload for field in required_fields):
        raise HTTPException(status_code=400, detail=f"Missing required fields: {required_fields}")

    response_text = await generate_response(
        call_id=payload["call_id"],
        agent=payload["agent"],
        context=payload.get("context", ""),
        user_input=payload["input"]
    )

    return {
        "trace_id": trace_id,
        "call_id": payload["call_id"],
        "response": response_text
    }
