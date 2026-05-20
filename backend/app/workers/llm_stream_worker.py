import asyncio
from app.redis.redis_client import redis_client

async def llm_stream_worker(call_id: str):
    print(f"Starting LLM stream worker for {call_id}")
    while True:
        try:
            text = await redis_client.lpop(f"call:{call_id}:stt_stream")
            
            if not text:
                await asyncio.sleep(0.01)
                continue
                
            tokens = fake_llm_stream(text)
            
            for token in tokens:
                await redis_client.rpush(f"call:{call_id}:llm_stream", token)
        except Exception as e:
            print(f"LLM worker error: {e}")
            await asyncio.sleep(1)

def fake_llm_stream(text: str) -> list:
    # In reality, streams token-by-token from an LLM
    return ["Sure,", " I", " can", " help", " you"]

if __name__ == "__main__":
    # Example execution
    asyncio.run(llm_stream_worker("call_1"))
