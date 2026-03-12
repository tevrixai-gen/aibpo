import asyncio
import logging
from fastapi import FastAPI
from infrastructure.kafka.kafka_client import kafka_client
from services.llm_service.gemini_client import gemini_client
from core.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Analytics Service")

async def analyze_conversation(call_id: str, transcript: str):
    """
    Analyzes the conversation to determine customer interest and provide feedback.
    """
    prompt = f"""
    Analyze the following conversation between a BPO executive (Anjali) and a customer.
    Conversation:
    {transcript}
    
    Tasks:
    1. Determine if the customer is 'Interested', 'Not Interested', or 'Neutral'.
    2. Provide a brief summary of the customer's sentiment.
    3. Suggest one improvement for the AI's response for the next call to ensure it never fails.
    
    Output Format:
    Result: [Interested/Not Interested/Neutral]
    Summary: [Brief summary]
    Improvement: [Suggested improvement]
    """
    
    analysis = ""
    async for chunk in gemini_client.get_streaming_response("You are an expert conversation analyst.", [{"role": "user", "content": prompt}]):
        analysis += chunk
    
    logger.info(f"Analysis for call {call_id}: {analysis}")
    # Here you would typically save this to the database (Postgres)
    return analysis

async def kafka_consumer_loop():
    """
    Listens for call completion events from Kafka.
    """
    consumer = kafka_client.get_consumer("call_events", "analytics_group")
    await consumer.start()
    try:
        async for msg in consumer:
            event = msg.value
            if event.get("type") == "call_completed":
                call_id = event.get("call_id")
                transcript = event.get("transcript")
                logger.info(f"Received call_completed event for {call_id}")
                await analyze_conversation(call_id, transcript)
    finally:
        await consumer.stop()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(kafka_consumer_loop())

@app.get("/health")
async def health():
    return {"status": "analytics_ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
