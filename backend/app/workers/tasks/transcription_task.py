# app/workers/tasks/transcription_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.transcription_task.transcribe_call",
    bind=True, max_retries=2, default_retry_delay=30,
    queue="ai_pipeline",
    soft_time_limit=180, time_limit=210,
)
def transcribe_call(self, call_id: str, audio_object_key: str, company_id: str):
    """
    AI transcription task:
    1. Fetch audio from MinIO using signed URL
    2. Send to Deepgram / Whisper
    3. Persist transcript to DB + ClickHouse
    """
    try:
        logger.info(f"[TranscriptionTask] Transcribing call_id={call_id}")
        from app.services.stt_service import STTService
        # TODO: transcript = await STTService.transcribe(audio_object_key)
        logger.info(f"[TranscriptionTask] Done call_id={call_id}")
    except Exception as exc:
        logger.error(f"[TranscriptionTask] Failed call_id={call_id}: {exc}")
        raise self.retry(exc=exc)
