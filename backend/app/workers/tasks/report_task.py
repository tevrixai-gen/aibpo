# app/workers/tasks/report_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.report_task.generate_daily_report",
    bind=True, max_retries=2, default_retry_delay=60,
    queue="analytics",
    soft_time_limit=300, time_limit=360,
)
def generate_daily_report(self, company_id: str, report_date: str):
    """
    Generate daily analytics report:
    1. Query ClickHouse for call stats
    2. Build DailyReport row in Postgres
    3. Optionally email PDF to company admin
    """
    try:
        logger.info(f"[ReportTask] Generating report company={company_id} date={report_date}")
        # TODO: query ClickHouse → build DailyReport → trigger email_task
        logger.info(f"[ReportTask] Done company={company_id}")
    except Exception as exc:
        logger.error(f"[ReportTask] Failed company={company_id}: {exc}")
        raise self.retry(exc=exc)


@celery_app.task(
    name="app.workers.tasks.report_task.export_analytics",
    bind=True, max_retries=1, default_retry_delay=60,
    queue="analytics",
    soft_time_limit=600, time_limit=660,
)
def export_analytics(self, company_id: str, export_format: str = "csv"):
    """Export full analytics dump to MinIO and notify user."""
    try:
        logger.info(f"[ReportTask] Exporting analytics company={company_id} fmt={export_format}")
    except Exception as exc:
        raise self.retry(exc=exc)
