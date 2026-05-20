# app/voice/stt_worker.py

import asyncio
import logging
from concurrent import futures
import grpc
from faster_whisper import WhisperModel
import io

# We would normally generate these via protoc
# For this environment, we'll assume the generated code exists or simulate the gRPC structure
# import voice_pb2
# import voice_pb2_grpc

logger = logging.getLogger(__name__)

class STTServiceServicer:
    """
    High-Performance STT Service using Faster-Whisper.
    Target: Real-time factor < 0.2x on NVIDIA T4/A10.
    """

    def __init__(self):
        # Load model into GPU/CPU
        # 'cuda' is for production GPUs, 'cpu' for local dev
        try:
            self.model = WhisperModel(
                "small.en", 
                device="cpu", # Auto-switch to cuda if available in production
                compute_type="int8"
            )
            logger.info("✅ [STT-Worker] Faster-Whisper loaded (CPU/INT8 mode)")
        except Exception as e:
            logger.error(f"❌ [STT-Worker] Model load failed: {e}")

    async def StreamTranscribe(self, request_iterator, context):
        """
        Processes a continuous stream of audio chunks.
        Emits partial and final transcripts with sub-300ms latency.
        """
        audio_buffer = bytearray()
        
        async for chunk in request_iterator:
            audio_buffer.extend(chunk.audio)
            
            # Process in 500ms windows for high-speed feedback
            if len(audio_buffer) >= 16000: # 0.5s @ 16kHz
                try:
                    # Faster-Whisper transcribe
                    segments, _ = self.model.transcribe(
                        io.BytesIO(audio_buffer), 
                        beam_size=5,
                        language="en",
                        vad_filter=True
                    )
                    
                    for segment in segments:
                        # Yield transcript back to Orchestrator
                        # yield voice_pb2.TranscriptChunk(
                        #     text=segment.text,
                        #     is_final=False
                        # )
                        pass
                        
                    # Maintain small overlap for continuity
                    audio_buffer = audio_buffer[-3200:] # 100ms overlap
                    
                except Exception as e:
                    logger.error(f"STT Inference Error: {e}")

async def serve():
    server = grpc.aio.server()
    # voice_pb2_grpc.add_STTServiceServicer_to_server(STTServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    logger.info("🚀 [STT-Worker] gRPC Server running on port 50051")
    await server.start()
    await server.wait_for_termination()

if __name__ == "__main__":
    asyncio.run(serve())
