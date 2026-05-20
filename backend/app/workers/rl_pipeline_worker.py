import logging
import json
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

class RLPipelineWorker:
    """
    Reinforcement Learning Pipeline.
    In an API-first stack (Groq/OpenAI), true real-time weight updating (PPO/DPO) is impossible.
    Instead, we use a hybrid approach:
    1. Fast Loop (RAG): Instantly inject "winning" call transcripts into the system prompt of future calls.
    2. Slow Loop (LoRA): Format successful calls into JSONL for nightly automated fine-tuning via Fireworks.ai or OpenAI.
    """

    @staticmethod
    async def extract_winning_call(call_id: str, success_score: float, transcript: list):
        """
        Triggered at the end of a call if it resulted in a Sale / High CSAT.
        """
        if success_score < 0.9:
            return  # Only learn from the absolute best calls

        logger.info(f"RL PIPELINE: Call {call_id} marked as a Winner. Extracting for learning.")

        # 1. FAST LOOP: Add to Vector DB / Cache for prompt injection (In-Context RL)
        winning_snippet = json.dumps(transcript[-4:]) # Last 4 turns are usually the closing deal
        await redis_client.lpush("rl:winning_snippets", winning_snippet)
        
        # Keep only the top 100 snippets
        await redis_client.ltrim("rl:winning_snippets", 0, 99)

        # 2. SLOW LOOP: Append to a JSONL dataset file for nightly fine-tuning
        # (ShareGPT / OpenAI Chat format)
        dataset_entry = {
            "messages": [
                {"role": "system", "content": "You are a top-performing AI BPO agent."},
                *[{"role": "user" if msg['speaker'] == "human" else "assistant", "content": msg['text']} for msg in transcript]
            ]
        }
        
        # In a real FAANG system, push this to Amazon S3 or MinIO
        with open("scratch/rl_training_dataset.jsonl", "a") as f:
            f.write(json.dumps(dataset_entry) + "\n")
            
        logger.info(f"RL PIPELINE: Call {call_id} appended to fine-tuning dataset.")

    @staticmethod
    async def get_winning_context() -> str:
        """
        Used by the LLM Stream Worker to pull recent successful strategies into the prompt.
        """
        snippets = await redis_client.lrange("rl:winning_snippets", 0, 2)
        if not snippets:
            return ""
            
        context = "Here are examples of how recent successful calls were closed:\n"
        for i, s in enumerate(snippets):
            context += f"Example {i+1}: {s}\n"
            
        return context
