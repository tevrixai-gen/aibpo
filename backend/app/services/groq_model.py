import os
import aiohttp
import logging

logger = logging.getLogger(__name__)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

async def llama_generate(prompt: str, model: str = "8b") -> str:
    if not GROQ_API_KEY:
        logger.warning("GROQ_API_KEY missing. Mocking response.")
        return "This is a mock Groq response."

    model_name = "llama3-8b-8192" if model == "8b" else "llama3-70b-8192"
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 150 # Keep responses short for voice UX
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as resp:
                data = await resp.json()
                return data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.error(f"Groq API Error: {e}")
        return "I am experiencing network issues. Let me transfer you."
