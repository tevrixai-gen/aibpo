import logging
import json
from app.workers.rl_pipeline_worker import RLPipelineWorker
from app.queue.kafka_producer import KafkaProducerService

logger = logging.getLogger(__name__)

class CallEvaluatorWorker:
    """
    The Teacher Model. 
    Runs completely offline (background task) after a call disconnects.
    Uses a slow, highly intelligent model (e.g., GPT-4o) to grade the fast model's (Llama-3) performance.
    """
    
    @staticmethod
    async def evaluate_call(call_id: str, transcript: list):
        logger.info(f"EVALUATOR: Grading call {call_id}...")
        
        # In production, this calls OpenAI GPT-4o API with a prompt like:
        # "Score this BPO call transcript from 0.0 to 1.0 based on persuasion, 
        # compliance, and customer satisfaction."
        
        # Mock evaluation logic
        is_sale_closed = any("credit card" in msg.get("text", "").lower() for msg in transcript)
        is_angry = any("supervisor" in msg.get("text", "").lower() for msg in transcript)
        
        score = 0.5
        if is_sale_closed and not is_angry:
            score = 0.95
        elif is_angry:
            score = 0.2
            
        logger.info(f"EVALUATOR: Call {call_id} scored {score}")
        
        # If the call was a massive success, send it to the RL Pipeline
        if score >= 0.9:
            await RLPipelineWorker.extract_winning_call(call_id, score, transcript)
            
        # Update analytics DB
        producer = KafkaProducerService()
        producer.send("call_analytics", {
            "call_id": call_id,
            "quality_score": score
        })

async def process_post_call_evaluation(data: dict):
    call_id = data.get("call_id")
    transcript = data.get("transcript", [])
    await CallEvaluatorWorker.evaluate_call(call_id, transcript)
