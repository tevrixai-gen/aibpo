# app/voice/tts_client.py

import grpc
import logging
# from proto import voice_pb2, voice_pb2_grpc

logger = logging.getLogger(__name__)

class TTSClient:
    def __init__(self, target="localhost:50052"):
        self.target = target
        self.channel = grpc.aio.insecure_channel(target)
        # self.stub = voice_pb2_grpc.TTSServiceStub(self.channel)

    async def stream_synthesize(self, text_generator):
        """
        Connects to the TTS gRPC worker and yields audio chunks.
        """
        # try:
        #     async for audio in self.stub.StreamSynthesize(text_generator):
        #         yield audio.audio
        # except Exception as e:
        #     logger.error(f"TTS gRPC error: {e}")
        pass
