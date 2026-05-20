from app.queue.kafka_producer import KafkaProducerService
import logging

logger = logging.getLogger(__name__)
producer = KafkaProducerService()

async def process_decision(data: dict):
    # FSM / Flow Logic moved out of Orchestrator
    logger.info(f"Processing decision for {data}")
    
    # Analyze the input to decide next step
    next_step = "escalate" if data.get("intent") == "angry" else "continue"
    
    # Route to next worker via Kafka
    producer.send(
        topic="call_tasks",
        value={"action": next_step, "call_id": data.get("call_id")},
        key=data.get("call_id")
    )
    return next_step
