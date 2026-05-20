import asyncio
import logging
import os
from app.voice.core.event_bus.redis_bus import EventBus
from openai import AsyncOpenAI
from app.services.vector_search_service import VectorSearchService

logger = logging.getLogger(__name__)

class LLMWorker:
    def __init__(self):
        self.bus = EventBus(url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        # Initialize OpenAI client for fallback or main usage
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY", "sk-..."))

    async def initialize(self):
        await self.bus.connect()

    async def run_phi3(self, text):
        # Placeholder for local Phi-3 execution
        return f"Phi-3 response to: {text}"

    async def run_llama8b(self, text):
        # Placeholder for local Llama-3-8B execution
        return f"Llama-3 response to: {text}"

    async def run_gpt4o(self, text, context=""):
        try:
            prompt = f"Context:\n{context}\n\nUser Question: {text}" if context else text
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant with access to long-term memory."},
                    {"role": "user", "content": prompt}
                ],
                stream=True
            )
            return response
        except Exception as e:
            logger.error(f"❌ [LLM] OpenAI Error: {e}")
            return None

    async def run(self):
        await self.initialize()
        logger.info("🤖 [LLM] Worker is listening for LLM requests...")
        
        async for msg in self.bus.subscribe("llm_request"):
            try:
                session_id = msg.get("session_id")
                text = msg.get("text")
                intent = msg.get("intent", "generic")
                
                logger.info(f"⚡ [LLM] Generating response for session {session_id} (Intent: {intent})")
                
                # 1. Long-Term Memory Retrieval (RAG)
                # In production, company_id should come from session data
                company_id = "default" 
                context_chunks = await VectorSearchService.search(company_id, text, top_k=3)
                context = "\n---\n".join(context_chunks)
                if context:
                    logger.info(f"📚 [LLM] Retrieved {len(context_chunks)} context chunks from memory.")

                # 2. Routing logic
                if intent == "simple":
                    response_text = await self.run_phi3(text)
                    await self.bus.publish("llm_response", {
                        "session_id": session_id,
                        "text": response_text
                    })
                else:
                    # Defaulting to GPT-4o-mini streaming for the "FAANG" feel
                    stream = await self.run_gpt4o(text, context=context)
                    if stream:
                        full_response = ""
                        async for chunk in stream:
                            token = chunk.choices[0].delta.content
                            if token:
                                full_response += token
                                # Publish individual tokens for TTS streaming
                                await self.bus.publish("llm_token", {
                                    "session_id": session_id,
                                    "token": token
                                })
                        
                        # Finally publish the complete response
                        await self.bus.publish("llm_response", {
                            "session_id": session_id,
                            "text": full_response
                        })
            except Exception as e:
                logger.error(f"❌ [LLM] Error in LLM routing: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    worker = LLMWorker()
    asyncio.run(worker.run())
