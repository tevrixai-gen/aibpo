import google.generativeai as genai
import logging
from typing import List, Dict, AsyncGenerator
from core.config import settings

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(settings.LLM_PRIMARY_MODEL)
        else:
            self.model = None
            logger.warning("GEMINI_API_KEY not set. GeminiClient will operate in mock mode.")

    async def get_streaming_response(self, system_prompt: str, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        """
        Streams response from Gemini.
        """
        if not self.model:
            yield "This is a mock response from the Gemini service."
            return

        try:
            # Reformatting messages for Gemini
            chat = self.model.start_chat(history=[])
            
            prompt = f"{system_prompt}\n\n"
            for msg in messages:
                role = "Customer" if msg["role"] == "user" else "Assistant"
                prompt += f"{role}: {msg['content']}\n"
            
            response = await asyncio.to_thread(self.model.generate_content, prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error(f"Gemini Streaming Error: {e}")
            yield "I apologize, but I encountered an error. How else can I help?"

    async def get_embeddings(self, text: str) -> List[float]:
        """
        Generates embeddings for RAG using Gemini.
        """
        if not self.api_key:
            return [0.0] * settings.PINECONE_DIMENSION

        try:
            result = genai.embed_content(
                model="models/text-embedding-004",
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Embedding Generation Error: {e}")
            return [0.0] * settings.PINECONE_DIMENSION

gemini_client = GeminiClient()
