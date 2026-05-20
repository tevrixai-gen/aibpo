# app/voice/stt_client.py

import grpc
import logging
# from proto import voice_pb2, voice_pb2_grpc

logger = logging.getLogger(__name__)

class STTClient:
    def __init__(self, target="localhost:50051"):
        self.target = target
        self.channel = grpc.aio.insecure_channel(target)
        # self.stub = voice_pb2_grpc.STTServiceStub(self.channel)

    async def stream_transcribe(self, audio_generator):
        """
        Connects to the STT gRPC worker and yields transcripts.
        """
        # try:
        #     async for transcript in self.stub.StreamTranscribe(audio_generator):
        #         yield transcript
        # except Exception as e:
        #     logger.error(f"STT gRPC error: {e}")
        pass
