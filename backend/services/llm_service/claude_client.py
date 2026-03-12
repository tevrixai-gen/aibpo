import anthropic
import logging
from typing import List, Dict
from core.config import settings

logger = logging.getLogger(__name__)

class ClaudeClient:
    def __init__(self):
        self.api_key = settings.ANTHROPIC_API_KEY
        if self.api_key:
            self.client = anthropic.AsyncAnthropic(api_key=self.api_key)
        else:
            self.client = None
            logger.warning("ANTHROPIC_API_KEY not set. ClaudeClient will operate in mock mode.")

    async def get_streaming_response(self, system_prompt: str, messages: List[Dict[str, str]]):
        """
        Streams response from Claude with Prompt Caching (Beta).
        """
        if not self.client:
            yield "This is a mock response from the LLM service."
            return

        try:
            # Note: Prompt caching in Anthropic requires specific headers or beta features
            # This implementation assumes the standard async stream with caching enabled at the provider level
            async with self.client.messages.stream(
                model="claude-3-5-sonnet-20240620",
                max_tokens=1024,
                system=[
                    {
                        "type": "text",
                        "text": system_prompt,
                        "cache_control": {"type": "ephemeral"} # Enabling cache for the system prompt
                    }
                ],
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except Exception as e:
            logger.error(f"Claude Streaming Error: {e}")
            yield "I apologize, but I encountered an error. How else can I help?"

claude_client = ClaudeClient()
