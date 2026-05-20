# app/workers/tasks/recording_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.recording_task.process_call_recording",
    bind=True, max_retries=3, default_retry_delay=15,
    queue="sip_queue",
    soft_time_limit=120, time_limit=150,
)
def process_call_recording(self, call_id: str, recording_url: str, company_id: str):
    """
    Download call recording → upload to MinIO with versioned key → update DB.
    Runs in sip_queue to keep AI pipeline queue unblocked.
    """
    try:
        logger.info(f"[RecordingTask] Processing call_id={call_id}")
        from app.services.file_storage_service import FileStorageService
        # TODO: download from recording_url, call FileStorageService.upload_file()
        logger.info(f"[RecordingTask] Done call_id={call_id}")
    except Exception as exc:
        logger.error(f"[RecordingTask] Failed call_id={call_id}: {exc}")
        raise self.retry(exc=exc)
