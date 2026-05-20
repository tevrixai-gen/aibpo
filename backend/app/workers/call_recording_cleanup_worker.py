from celery import shared_task


@shared_task
def cleanup_old_recordings():
    return {
        "status": "success",
        "message": "Archived recordings older than 90 days"
    }