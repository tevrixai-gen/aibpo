# services/llm_client.py

import asyncio
import logging
from openai import AsyncOpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)

client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY,
    timeout=settings.LLM_REQUEST_TIMEOUT
)

async def _call(model, prompt, temperature=None, max_tokens=None):
    return await client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature or settings.OPENAI_TEMPERATURE,
        max_tokens=max_tokens or settings.OPENAI_MAX_TOKENS
    )

async def call_llm(prompt, temperature=None, max_tokens=None):
    delay = 0.5
    last_error = None

    for attempt in range(settings.LLM_MAX_RETRIES):
        try:
            res = await _call(settings.OPENAI_MODEL, prompt, temperature, max_tokens)
            return res.choices[0].message.content

        except Exception as e:
            last_error = e
            logger.error(f"LLM Call failed (Attempt {attempt+1}/{settings.LLM_MAX_RETRIES}): {str(e)}")
            if attempt == settings.LLM_MAX_RETRIES - 1:
                break
            await asyncio.sleep(delay)
            delay *= 2

    # Fallback logic
    logger.warning(f"Triggering Fallback LLM due to: {str(last_error)}")
    try:
        res = await _call(settings.OPENAI_FALLBACK_MODEL, prompt, temperature, max_tokens)
        return res.choices[0].message.content
    except Exception as e:
        logger.error(f"Fallback LLM also failed: {str(e)}")
        raise e
