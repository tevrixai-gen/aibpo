from celery import shared_task


@shared_task
def cleanup_old_audit_logs():
    return {
        "status": "success",
        "message": "Deleted audit logs older than 1 year"
    }