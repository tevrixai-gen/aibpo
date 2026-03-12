import asyncio
import json
import logging
from infrastructure.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

class SummaryWorker:
    """
    Layer 17: Async Worker (Summary).
    Processes call transcripts after completion to generate CRM summaries.
    """
    def __init__(self, queue_name: str = "call_summaries"):
        self.queue_name = queue_name
        self.is_running = True

    async def start(self):
        logger.info(f"Summary Worker started, listening on {self.queue_name}")
        while self.is_running:
            try:
                # Mocking a queue pop from Redis
                # In production: message = await redis_client.blpop(self.queue_name, timeout=5)
                await asyncio.sleep(2) 
                
                # Mock processable data
                call_id = "test_call_678"
                transcript = "User asked about EMI. AI explained the 12-month plan."
                
                await self.generate_summary(call_id, transcript)
            except Exception as e:
                logger.error(f"Summary Worker Error: {e}")

    async def generate_summary(self, call_id: str, transcript: str):
        """Uses LLM (offline or async) to condense the call into a CRM-ready format."""
        logger.info(f"Generating summary for {call_id}...")
        summary = f"SUMMARY: {transcript[:50]}..."
        
        # Save summary to DB or notify CRM worker
        logger.info(f"Summary stored for {call_id}: {summary}")

if __name__ == "__main__":
    worker = SummaryWorker()
    asyncio.run(worker.start())
