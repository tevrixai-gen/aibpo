# services/live_call_cache_service.py

import json
from datetime import datetime


class LiveCallCacheService:

    LIVE_CALL_TTL = 7200

    @staticmethod
    def store_transcript(redis_client, call_id: str, text: str):
        redis_client.set(f"call:{call_id}:transcript", text)

    @staticmethod
    def store_sentiment(redis_client, call_id: str, score: float):
        redis_client.set(f"call:{call_id}:sentiment", score)

    @staticmethod
    def create_live_call(redis_client, call_session_id, payload):
        key = f"live_call:{call_session_id}"

        redis_client.setex(
            key,
            LiveCallCacheService.LIVE_CALL_TTL,
            json.dumps(payload)
        )

    @staticmethod
    def get_live_call(redis_client, call_session_id):
        key = f"live_call:{call_session_id}"

        data = redis_client.get(key)

        if not data:
            return None

        return json.loads(data)

    @staticmethod
    def update_live_call_stage(
        redis_client,
        call_session_id,
        stage
    ):
        call = LiveCallCacheService.get_live_call(
            redis_client,
            call_session_id
        )

        if not call:
            return

        call["current_stage"] = stage
        call["last_activity_time"] = datetime.utcnow().isoformat()

        LiveCallCacheService.create_live_call(
            redis_client,
            call_session_id,
            call
        )

    @staticmethod
    def end_live_call(redis_client, call_session_id):
        key = f"live_call:{call_session_id}"
        redis_client.delete(key)