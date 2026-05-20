import logging
from openai import AsyncOpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)

OPENAI_API_KEY = settings.OPENAI_API_KEY

async def gpt_generate(prompt: str) -> str:
    """
    Generate response using GPT-4o via official AsyncOpenAI client.
    """
    if not OPENAI_API_KEY:
        logger.warning("[LLM] OPENAI_API_KEY missing. Mocking response.")
        return "This is a mock GPT-4o response."

    try:
        client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,  # Keep responses short and conversational
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"[LLM] OpenAI API Error: {e}")
        return "I am experiencing network issues. Let me transfer you."
