"""
app/telephony/livekit_service.py
=================================
LiveKit SFU Integration — Room & SIP Ingress Management

Responsibilities:
  1. Create LiveKit rooms per call (call_id = room name)
  2. Generate access tokens for AI worker participants
  3. Register SIP participant (inbound from FreeSWITCH)
  4. Trigger AI worker to join the room
  5. Room teardown on call end

LiveKit flow:
  FreeSWITCH (RTP) → LiveKit SIP Ingress → Room
                                              ↑
                                         AI Worker (joins as participant)
                                              ↓
                                         STT → LLM → TTS → Room audio
"""

import asyncio
import logging
import os
import time
from typing import Optional

import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

# LiveKit Server SDK — pip install livekit
try:
    from livekit import api as livekit_api
    from livekit.api import LiveKitAPI, VideoGrants, AccessToken
    LIVEKIT_AVAILABLE = True
except ImportError:
    LIVEKIT_AVAILABLE = False
    logger.warning("[LiveKit] SDK not installed. pip install livekit")

LIVEKIT_URL         = os.getenv("LIVEKIT_URL", "http://livekit:7880")
LIVEKIT_API_KEY     = os.getenv("LIVEKIT_API_KEY", "")
LIVEKIT_API_SECRET  = os.getenv("LIVEKIT_API_SECRET", "")

# AI Worker joins each room as this identity
AI_PARTICIPANT_IDENTITY = "ai-bpo-agent"
AI_WORKER_TOKEN_TTL     = 7200   # 2h


class LiveKitService:
    """
    Manages LiveKit rooms and participant tokens for the AI call pipeline.
    All methods are async-safe and designed for high concurrency.
    """

    # ── Room Lifecycle ─────────────────────────────────────────────────────

    @staticmethod
    async def create_room(call_id: str, max_participants: int = 10) -> Optional[dict]:
        """
        Create a LiveKit room for this call.
        Room name = call_id (UUID) for 1:1 correlation.
        Returns room info dict or None on failure.
        """
        if not LIVEKIT_AVAILABLE:
            logger.warning("[LiveKit] SDK not available — skipping room creation")
            return {"name": call_id, "mock": True}

        try:
            async with LiveKitAPI(LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET) as lk:
                room = await lk.room.create_room(
                    api=livekit_api.CreateRoomRequest(
                        name=call_id,
                        empty_timeout=30,          # Destroy room 30s after last participant
                        max_participants=max_participants,
                    )
                )
                logger.info(f"[LiveKit] Room created: {room.name} | SID={room.sid}")
                return {"name": room.name, "sid": room.sid}
        except Exception as e:
            logger.error(f"[LiveKit] Room creation failed for {call_id}: {e}")
            return None

    @staticmethod
    async def delete_room(call_id: str) -> bool:
        """Tear down room when call ends."""
        if not LIVEKIT_AVAILABLE:
            return True
        try:
            async with LiveKitAPI(LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET) as lk:
                await lk.room.delete_room(api=livekit_api.DeleteRoomRequest(room=call_id))
                logger.info(f"[LiveKit] Room deleted: {call_id}")
                return True
        except Exception as e:
            logger.error(f"[LiveKit] Room deletion failed: {e}")
            return False

    # ── Access Token Generation ────────────────────────────────────────────

    @staticmethod
    def generate_ai_token(call_id: str, identity: str = AI_PARTICIPANT_IDENTITY) -> str:
        """
        Generate a LiveKit access token for the AI worker participant.
        The worker subscribes to caller audio and publishes TTS audio back.
        """
        if not LIVEKIT_AVAILABLE:
            return "mock-token"

        token = AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        token.identity = identity
        token.ttl = AI_WORKER_TOKEN_TTL
        token.add_grant(VideoGrants(
            room_join=True,
            room=call_id,
            can_subscribe=True,
            can_publish=True,
            can_publish_data=True,
        ))
        return token.to_jwt()

    @staticmethod
    def generate_sip_token(call_id: str, sip_identity: str) -> str:
        """
        Generate token for SIP participant (FreeSWITCH / caller side).
        Subscribe-only from AI perspective (AI will publish back).
        """
        if not LIVEKIT_AVAILABLE:
            return "mock-sip-token"

        token = AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        token.identity = sip_identity
        token.ttl = AI_WORKER_TOKEN_TTL
        token.add_grant(VideoGrants(
            room_join=True,
            room=call_id,
            can_subscribe=True,
            can_publish=True,
        ))
        return token.to_jwt()

    # ── SIP Participant Management ─────────────────────────────────────────

    @staticmethod
    async def dispatch_ai_worker(call_id: str, call_meta: dict) -> bool:
        """
        Signal the AI Worker service to join a LiveKit room.
        The worker is a separate process (can be on GPU node).

        In production: this publishes to a Redis queue / Kafka topic.
        The AI worker pool picks it up and connects to LiveKit.
        """
        from app.kafka.producer import publish_event
        try:
            token = LiveKitService.generate_ai_token(call_id)
            publish_event("ai_worker_dispatch", {
                "event": "join_room",
                "call_id": call_id,
                "room": call_id,
                "livekit_url": LIVEKIT_URL,
                "token": token,
                "meta": call_meta,
                "ts": time.time(),
            }, key=call_id)
            logger.info(f"[LiveKit] AI worker dispatched for room: {call_id}")
            return True
        except Exception as e:
            logger.error(f"[LiveKit] Worker dispatch failed: {e}")
            return False

    @staticmethod
    async def list_participants(call_id: str) -> list:
        """List current room participants — for debugging / monitoring."""
        if not LIVEKIT_AVAILABLE:
            return []
        try:
            async with LiveKitAPI(LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET) as lk:
                resp = await lk.room.list_participants(
                    api=livekit_api.RoomParticipantIdentity(room=call_id)
                )
                return [{"identity": p.identity, "state": p.state} for p in resp.participants]
        except Exception as e:
            logger.error(f"[LiveKit] list_participants failed: {e}")
            return []
