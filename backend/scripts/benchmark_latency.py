import asyncio
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def mock_stt_stream(audio_chunk: bytes) -> str:
    """Mock STT taking ~80ms"""
    await asyncio.sleep(0.08)
    return "hello i need help with my credit card"

async def mock_llm_stream(text: str):
    """Mock streaming LLM yielding tokens every ~15ms (Groq speeds)"""
    await asyncio.sleep(0.15) # TTFT (Time to First Token)
    words = ["I", " can", " certainly", " help", " you", " with", " that."]
    for word in words:
        await asyncio.sleep(0.015)
        yield word

async def mock_tts_stream(text: str) -> bytes:
    """Mock TTS generating audio taking ~100ms"""
    await asyncio.sleep(0.10)
    return b"audio_bytes"

async def benchmark_single_call(call_id: int):
    """Measures the exact latency of the entire pipelined process"""
    start_time = time.time()
    
    audio_input = b"fake_audio_stream"
    
    # 1. STT
    stt_start = time.time()
    text = await mock_stt_stream(audio_input)
    stt_latency = time.time() - stt_start
    
    # 2. LLM + TTS Streaming
    llm_start = time.time()
    first_audio_byte_time = None
    
    async for token in mock_llm_stream(text):
        if first_audio_byte_time is None:
            # Measure time to FIRST audio byte generated from FIRST token
            # This is the actual perceived latency by the human
            audio_out = await mock_tts_stream(token)
            first_audio_byte_time = time.time()
            break # For benchmark, we just care about the first perceived response

    total_latency = first_audio_byte_time - start_time
    
    logger.info(f"Call {call_id} Latency Breakdown:")
    logger.info(f"  STT Latency: {stt_latency * 1000:.0f}ms")
    logger.info(f"  LLM TTFT + TTS Latency: {(first_audio_byte_time - llm_start) * 1000:.0f}ms")
    logger.info(f"  --> TOTAL PERCEIVED LATENCY: {total_latency * 1000:.0f}ms\n")
    return total_latency

async def run_throughput_test(concurrent_calls: int = 100):
    logger.info(f"--- STARTING THROUGHPUT BENCHMARK FOR {concurrent_calls} CONCURRENT CALLS ---")
    start = time.time()
    
    tasks = [benchmark_single_call(i) for i in range(concurrent_calls)]
    results = await asyncio.gather(*tasks)
    
    avg_latency = sum(results) / len(results)
    total_time = time.time() - start
    
    logger.info("--- BENCHMARK RESULTS ---")
    logger.info(f"Total Calls: {concurrent_calls}")
    logger.info(f"Average Perceived Latency: {avg_latency * 1000:.0f}ms")
    logger.info(f"Total Execution Time: {total_time:.2f}s")
    
if __name__ == "__main__":
    asyncio.run(run_throughput_test(concurrent_calls=50))
