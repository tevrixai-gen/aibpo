from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
import os
import json

from app.core.database import SessionLocal
from app.services.call_service import create_call, update_call_status
from app.core.redis import redis_client

router = APIRouter(prefix="/calls", tags=["Calls"])

# Default Twilio WebSocket URL - should be configured in env
TWILIO_WSS_URL = os.environ.get("TWILIO_WSS_URL", "wss://your-domain.com/api/v1/calls/ws/media-stream")

@router.post("/incoming")
async def handle_incoming_call(request: Request):
    """
    POST /api/v1/calls/incoming
    Webhook for Twilio. When a user dials the Twilio number, it hits this endpoint.
    Returns TwiML instructing Twilio to connect to the WebSocket Media Stream.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid", str(uuid4()))
    from_number = form_data.get("From", "Unknown")
    to_number = form_data.get("To", "Unknown")

    # Log/Create call asynchronously via Call Service
    call = create_call(
        user_id="00000000-0000-0000-0000-000000000000", # System user
        company_id="00000000-0000-0000-0000-000000000000", # System company
        phone_number=from_number
    )

    # Cache Twilio CallSid mapping to internal Call ID
    if redis_client:
        redis_client.set(f"twilio_sid:{call_sid}", str(call.id))

    # TwiML Response
    twiml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="{TWILIO_WSS_URL}" />
    </Connect>
</Response>"""

    return Response(content=twiml_response, media_type="text/xml")


@router.post("/outbound")
async def initiate_outbound_call(payload: dict):
    """
    POST /api/v1/calls/outbound
    Triggers an outbound call via Twilio REST API.
    """
    to_number = payload.get("to_number")
    from_number = payload.get("from_number")
    company_id = payload.get("company_id")
    
    if not to_number or not from_number:
        raise HTTPException(status_code=400, detail="Missing phone numbers")
        
    call = create_call(
        user_id="00000000-0000-0000-0000-000000000000",
        company_id=company_id,
        phone_number=to_number
    )
    
    # Twilio REST API initialization goes here (using twilio-python client)
    # client.calls.create(
    #     twiml=f'<Response><Connect><Stream url="{TWILIO_WSS_URL}"/></Connect></Response>',
    #     to=to_number,
    #     from_=from_number
    # )
    
    return {
        "success": True,
        "message": "Outbound call initiated",
        "data": {
            "call_id": str(call.id),
            "status": call.status
        }
    }


@router.post("/{call_id}/status")
async def update_status(call_id: UUID, payload: dict):
    """
    POST /api/v1/calls/{call_id}/status
    Updates the call status (e.g. from Twilio status callbacks).
    """
    status = payload.get("status")
    if not status:
        raise HTTPException(status_code=400, detail="Missing status")
        
    update_call_status(str(call_id), status)
    
    return {"success": True, "message": "Call status updated"}