"""
app/telephony/exotel_handler.py
================================
FAANG-Level Exotel Webhook Handler

Responsibilities:
  1. Validate Exotel signature (HMAC-SHA256)
  2. DID → Route lookup (Redis O(1), <1ms)
  3. Return ExoML response in <50ms total
  4. Publish call event to Kafka (async, non-blocking)
  5. Store DID→SIP mapping for Kamailio routing
"""

import asyncio
import hashlib
import hmac
import json
import logging
import time
import uuid
from typing import Optional

from fastapi import APIRouter, Form, Header, HTTPException, Request, Response
from fastapi.responses import PlainTextResponse

from app.core.config import settings
from app.core.redis import redis_client
from app.kafka.producer import publish_event
from app.services.call_orchestrator import CallOrchestrator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/telephony", tags=["Telephony — Exotel"])

# ── Constants ──────────────────────────────────────────────────────────────
KAMAILIO_SIP_URI = "sip:kamailio:5060"   # Internal Docker DNS
EXOML_CONTENT_TYPE = "text/xml"
DID_CACHE_TTL = 86400                     # 24h — DID routes rarely change
CALL_STATE_TTL = 7200                     # 2h — active call TTL


# ── Exotel Signature Verification ─────────────────────────────────────────

def _verify_exotel_signature(
    request_body: bytes,
    signature_header: str,
    secret: str,
) -> bool:
    """
    Verify Exotel webhook HMAC-SHA256 signature.
    Header format: sha256=<hex_digest>
    """
    if not secret or not signature_header:
        return True   # Skip in dev if secret not configured

    try:
        scheme, received_sig = signature_header.split("=", 1)
        if scheme != "sha256":
            return False
        expected = hmac.new(
            secret.encode(), request_body, hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, received_sig)
    except Exception:
        return False


# ── DID → Route Lookup ────────────────────────────────────────────────────

async def _resolve_did_route(did: str) -> str:
    """
    Redis O(1) lookup: did:<number> → SIP route URI.
    Falls back to Kamailio default if not found.
    """
    key = f"did:{did}"
    try:
        route = await redis_client.get(key)
        if route:
            return route.decode() if isinstance(route, bytes) else route
    except Exception as e:
        logger.warning(f"[DID-Lookup] Redis error: {e}")
    return KAMAILIO_SIP_URI


async def _register_did_route(did: str, sip_uri: str) -> None:
    """Write DID → SIP route into Redis for Kamailio to consume."""
    await redis_client.set(f"did:{did}", sip_uri, ex=DID_CACHE_TTL)


# ── ExoML Builders ────────────────────────────────────────────────────────

def _exoml_connect(sip_uri: str, call_id: str) -> str:
    """
    Returns ExoML that bridges the caller to your Kamailio/SIP stack.
    Exotel Passthru → Kamailio → FreeSWITCH → LiveKit → AI.
    """
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <Stream url="wss://{settings.FASTAPI_PUBLIC_HOST}/ws/call/{call_id}"/>
  </Connect>
</Response>"""


def _exoml_passthru(sip_uri: str) -> str:
    """
    Passthru ExoML: Exotel hands off raw SIP INVITE to your Kamailio.
    Used when the call path is fully SIP-native (no WebSocket needed).
    """
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Dial>
    <Sip>{sip_uri}</Sip>
  </Dial>
</Response>"""


def _exoml_reject() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Reject/>
</Response>"""


# ── Main Incoming Call Webhook ────────────────────────────────────────────

@router.post("/exotel/connect", response_class=PlainTextResponse)
async def exotel_incoming_call(
    request: Request,
    # Exotel POST params
    CallSid: Optional[str] = Form(None),
    From: Optional[str] = Form(None),
    To: Optional[str] = Form(None),
    Direction: Optional[str] = Form(None),
    Status: Optional[str] = Form(None),
    # Signature header
    x_exotel_signature: Optional[str] = Header(None, alias="X-Exotel-Signature"),
) -> Response:
    """
    ENTRY POINT for all Exotel inbound calls.

    Flow:
      Exotel → POST /exotel/connect
        → DID lookup (Redis <1ms)
        → Kafka event (async, non-blocking)
        → Return ExoML in <50ms
    """
    start_ts = time.monotonic()

    # 1. Signature verification
    body = await request.body()
    exotel_secret = getattr(settings, "EXOTEL_API_SECRET", "")
    if exotel_secret and not _verify_exotel_signature(body, x_exotel_signature or "", exotel_secret):
        logger.warning(f"[Exotel] Invalid signature from {request.client.host}")
        raise HTTPException(status_code=403, detail="Invalid signature")

    # 2. Normalise inputs
    call_sid = CallSid or str(uuid.uuid4())
    caller   = From or "unknown"
    did      = To or "unknown"

    logger.info(f"[Exotel] Incoming | SID={call_sid} FROM={caller} DID={did}")

    # 3. DID → SIP Route (Redis, sub-1ms)
    sip_route = await _resolve_did_route(did)

    # 4. Generate internal call ID for trace correlation
    call_id = str(uuid.uuid4())
    await redis_client.set(
        f"call:state:{call_id}",
        json.dumps({
            "call_id": call_id,
            "exotel_sid": call_sid,
            "caller": caller,
            "did": did,
            "sip_route": sip_route,
            "status": "connecting",
            "ts": time.time(),
        }),
        ex=CALL_STATE_TTL,
    )

    # 5. Map exotel SID → internal call ID
    await redis_client.set(f"exotel:sid:{call_sid}", call_id, ex=CALL_STATE_TTL)

    # 6. Publish call_initiated event to Kafka (ASYNC — does NOT block response)
    asyncio.create_task(_publish_call_initiated(call_id, call_sid, caller, did))

    # 7. Build ExoML response
    #    Mode A: WebSocket stream (AI takes over audio via WS)
    #    Mode B: SIP Passthru (full SIP path via Kamailio)
    #    We use Mode A by default (richer control), Mode B for SIP-only deployments
    fastapi_host = getattr(settings, "FASTAPI_PUBLIC_HOST", "")
    if fastapi_host:
        xml_response = _exoml_connect(sip_route, call_id)
    else:
        xml_response = _exoml_passthru(sip_route)

    elapsed_ms = (time.monotonic() - start_ts) * 1000
    logger.info(f"[Exotel] Response dispatched | call_id={call_id} | {elapsed_ms:.1f}ms")

    return Response(content=xml_response, media_type=EXOML_CONTENT_TYPE)


# ── Call Status Webhook ───────────────────────────────────────────────────

@router.post("/exotel/status", response_class=PlainTextResponse)
async def exotel_call_status(
    request: Request,
    CallSid: Optional[str] = Form(None),
    Status: Optional[str] = Form(None),
    Duration: Optional[str] = Form(None),
    RecordingUrl: Optional[str] = Form(None),
) -> Response:
    """
    Receives final call status from Exotel (completed, busy, no-answer, failed).
    Updates Redis state and emits Kafka event for analytics pipeline.
    """
    call_sid  = CallSid or "unknown"
    status    = Status or "unknown"
    duration  = int(Duration or 0)

    logger.info(f"[Exotel] Status update | SID={call_sid} STATUS={status} DURATION={duration}s")

    # Resolve internal call ID
    call_id_raw = await redis_client.get(f"exotel:sid:{call_sid}")
    call_id = (call_id_raw.decode() if isinstance(call_id_raw, bytes) else call_id_raw) or call_sid

    # Update call state
    state_raw = await redis_client.get(f"call:state:{call_id}")
    if state_raw:
        state = json.loads(state_raw)
        state.update({"status": status, "duration_seconds": duration, "recording_url": RecordingUrl})
        await redis_client.set(f"call:state:{call_id}", json.dumps(state), ex=CALL_STATE_TTL)

    # Emit async event — analytics pipeline picks this up
    asyncio.create_task(_publish_call_ended(call_id, call_sid, status, duration))

    return Response(content="", status_code=204)


# ── DID Registration Endpoint ─────────────────────────────────────────────

@router.post("/did/register")
async def register_did(payload: dict) -> dict:
    """
    Register DID → SIP route mapping.
    Called during company onboarding to map their Exophone to Kamailio.

    Body: { "did": "+91XXXXXXXXXX", "sip_uri": "sip:kamailio:5060" }
    """
    did     = payload.get("did", "").strip()
    sip_uri = payload.get("sip_uri", KAMAILIO_SIP_URI).strip()

    if not did:
        raise HTTPException(status_code=400, detail="did is required")

    await _register_did_route(did, sip_uri)
    logger.info(f"[DID] Registered: {did} → {sip_uri}")

    return {"success": True, "did": did, "sip_uri": sip_uri}


@router.get("/did/{did}/route")
async def get_did_route(did: str) -> dict:
    """Debug: inspect current DID routing."""
    route = await _resolve_did_route(did)
    return {"did": did, "sip_uri": route}


# ── Async Kafka Publishers ────────────────────────────────────────────────

async def _publish_call_initiated(call_id: str, exotel_sid: str, caller: str, did: str):
    try:
        publish_event("call_events", {
            "event_type": "call_initiated",
            "call_id": call_id,
            "exotel_sid": exotel_sid,
            "caller": caller,
            "did": did,
            "ts": time.time(),
        }, key=call_id)
    except Exception as e:
        logger.error(f"[Kafka] Failed to publish call_initiated: {e}")


async def _publish_call_ended(call_id: str, exotel_sid: str, status: str, duration: int):
    try:
        publish_event("call_events", {
            "event_type": "call_ended",
            "call_id": call_id,
            "exotel_sid": exotel_sid,
            "status": status,
            "duration_seconds": duration,
            "ts": time.time(),
        }, key=call_id)
    except Exception as e:
        logger.error(f"[Kafka] Failed to publish call_ended: {e}")
