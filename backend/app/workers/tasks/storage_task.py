# app/workers/tasks/storage_task.py
from app.workers.celery_app import celery_app
from app.services.file_storage_service import FileStorageService
import boto3
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="app.workers.tasks.storage_task.cleanup_old_logos")
def cleanup_old_logos(company_id: str):
    """
    STEP 9: Cleanup old logo files from MinIO.
    Keep the latest 2 versions to allow for quick rollback or cache expiration overlap.
    """
    s3 = boto3.client(
        "s3",
        endpoint_url=f"http://{settings.MINIO_ENDPOINT}" if not settings.MINIO_USE_SSL else f"https://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
    )
    
    prefix = f"companies/{company_id}/logo/"
    
    try:
        response = s3.list_objects_v2(Bucket=settings.MINIO_BUCKET, Prefix=prefix)
        if 'Contents' not in response:
            return

        # Sort by last modified date (newest first)
        objects = sorted(response['Contents'], key=lambda x: x['LastModified'], reverse=True)
        
        # Keep latest 2
        to_delete = objects[2:]
        
        if to_delete:
            delete_keys = [{'Key': obj['Key']} for obj in to_delete]
            s3.delete_objects(Bucket=settings.MINIO_BUCKET, Delete={'Objects': delete_keys})
            logger.info(f"Cleaned up {len(delete_keys)} old logos for company {company_id}")
            
    except Exception as e:
        logger.error(f"Failed to cleanup old logos for company {company_id}: {e}")
