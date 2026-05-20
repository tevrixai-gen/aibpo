# services/live_event_service.py

import json
from datetime import datetime


class LiveEventService:

    @staticmethod
    def publish_event(redis_client, company_id, event_type, payload):
        channel = f"company:{company_id}:live_events"

        event = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "payload": payload
        }

        redis_client.publish(channel, json.dumps(event))