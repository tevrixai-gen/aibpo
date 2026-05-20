import os
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)

# Initialize client. Needs OPENAI_API_KEY in environment.
client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy-key"))

async def generate_response(text: str, context: str) -> str:
    """
    Generate an AI response using OpenAI's chat completions.
    """
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": context},
                {"role": "user", "content": text}
            ],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        return "I'm sorry, I'm having trouble processing that right now."
