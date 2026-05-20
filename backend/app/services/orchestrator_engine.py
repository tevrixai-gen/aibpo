from app.queue.kafka_producer import KafkaProducerService
import logging

logger = logging.getLogger(__name__)
producer = KafkaProducerService()

class OrchestratorEngine:
    async def route(self, call_id: str, event: dict, tenant_id: str = None):
        """
        DUMB ROUTER: ONLY routing, zero business logic.
        Passes everything to Kafka where workers handle the thinking.
        """
        logger.info(f"Orchestrator routing event for call {call_id}: {event}")
        
        producer.send(
            topic="call_events",
            data={
                "call_id": call_id,
                "event": event
            },
            key=call_id,
            tenant_id=tenant_id
        )