import logging
from app.services.ai_agent import generate_response
from app.services.flow_engine import get_next_step
from app.core.redis import redis_client
from app.services.audio_engine import speech_to_text, text_to_speech

logger = logging.getLogger(__name__)

async def process_audio_stream(call_id: str, base64_audio: str) -> str:
    """
    Process inbound audio chunk:
    1. STT (Speech-to-Text)
    2. Flow Engine / AI Logic
    3. TTS (Text-to-Speech)
    Returns base64 encoded u-law audio payload to send back.
    """
    try:
        # Step 1: STT (Deepgram/Whisper)
        user_text = await speech_to_text(base64_audio)
        if not user_text:
            return None # Wait for more audio
            
        # Get live call state from Redis
        state_key = f"call_state:{call_id}"
        current_state = redis_client.get(state_key) if redis_client else "start"
        if not current_state:
            current_state = "start"
            
        # Retrieve Flow (Assumed loaded in Redis or fetched from DB)
        flow_data = get_call_flow(call_id)
        
        # Step 2: Flow Decision
        next_step = get_next_step(flow_data, current_state, user_text)
        
        # Step 3: AI Enhancement
        ai_reply = await generate_response(user_text, f"You are a sales agent. Current state: {current_state}")
        
        # Update State
        if redis_client:
            redis_client.set(state_key, next_step)
        
        # Step 4: TTS (ElevenLabs/AWS Polly)
        response_base64_audio = await text_to_speech(ai_reply)
        
        return response_base64_audio
        
    except Exception as e:
        logger.error(f"Error processing audio stream: {e}")
        return None

def get_call_flow(call_id: str) -> dict:
    # Mock flow data
    return {
      "start": {
        "message": "Hello, what do you need?",
        "conditions": [
          {"match": "price", "next": "pricing"},
          {"match": "product", "next": "product_info"}
        ],
        "default_next": "fallback"
      },
      "pricing": {
        "message": "Our price starts at 999",
        "default_next": "end"
      }
    }
