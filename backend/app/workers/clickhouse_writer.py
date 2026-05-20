"""
ClickHouse batch writer.
All log events flow here from the Kafka consumer.
"""
import logging
from app.core.clickhouse import get_clickhouse_client

logger = logging.getLogger(__name__)


def batch_insert_events(events: list[dict]) -> bool:
    """
    Batch-insert call events into ClickHouse call_events table.
    Returns True on success, False on failure.

    Expected event shape:
        { "call_id": str, "company_id": str, "event_type": str, "payload": str/dict }
    """
    if not events:
        return True

    client = get_clickhouse_client()
    if not client:
        logger.error("[ClickHouse] Writer: client unavailable — dropping batch of %d events", len(events))
        return False

    rows = []
    for event in events:
        payload = event.get("payload", {})
        rows.append((
            str(event.get("call_id", "")),
            str(event.get("company_id", "")),
            str(event.get("event_type", "")),
            str(payload) if not isinstance(payload, str) else payload,
        ))

    try:
        client.execute(
            "INSERT INTO call_events (call_id, company_id, event_type, payload) VALUES",
            rows,
        )
        logger.info("[ClickHouse] Inserted %d events", len(rows))
        return True
    except Exception as e:
        logger.error("[ClickHouse] Batch insert failed: %s", e)
        return False


def batch_insert_ai_logs(logs: list[dict]) -> bool:
    """Insert AI model usage logs — for cost tracking."""
    if not logs:
        return True

    client = get_clickhouse_client()
    if not client:
        return False

    rows = [
        (
            str(log.get("call_id", "")),
            str(log.get("company_id", "")),
            str(log.get("model_name", "")),
            int(log.get("prompt_tokens", 0)),
            int(log.get("response_tokens", 0)),
            float(log.get("cost_usd", 0.0)),
            int(log.get("latency_ms", 0)),
        )
        for log in logs
    ]

    try:
        client.execute(
            "INSERT INTO ai_model_logs (call_id, company_id, model_name, prompt_tokens, response_tokens, cost_usd, latency_ms) VALUES",
            rows,
        )
        return True
    except Exception as e:
        logger.error("[ClickHouse] AI log insert failed: %s", e)
        return False
