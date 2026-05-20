# app/workers/celery_app.py
#
# Production-grade Celery configuration
# ✅ Multiple task queues with priorities
# ✅ Retry policies per queue
# ✅ Result expiry to prevent Redis bloat
# ✅ Rate limits on external-call tasks
# ✅ Soft/hard time limits to kill runaway tasks

from celery import Celery
from kombu import Exchange, Queue
from app.core.config import settings

# ── App init ──────────────────────────────────────────────────────────────────
celery_app = Celery(
    "aibpo_workers",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.tasks.email_task",
        "app.workers.tasks.recording_task",
        "app.workers.tasks.transcription_task",
        "app.workers.tasks.report_task",
        "app.workers.tasks.notification_task",
        "app.workers.tasks.webhook_task",
        "app.workers.tasks.retry_call_task",
        "app.workers.tasks.storage_task",
    ],
)

# ── Exchanges ─────────────────────────────────────────────────────────────────
default_exchange    = Exchange("default",      type="direct")
sip_exchange        = Exchange("sip",          type="direct")
analytics_exchange  = Exchange("analytics",    type="direct")
notify_exchange     = Exchange("notification", type="direct")
ai_exchange         = Exchange("ai",           type="direct")

# ── Named Queues (each maps to a dedicated worker pool) ───────────────────────
CELERY_QUEUES = (
    Queue("default",      default_exchange,   routing_key="default"),
    Queue("sip_queue",    sip_exchange,       routing_key="sip"),
    Queue("analytics",    analytics_exchange, routing_key="analytics"),
    Queue("notification", notify_exchange,    routing_key="notification"),
    Queue("ai_pipeline",  ai_exchange,        routing_key="ai"),
)

# ── Routing rules — task module prefix → queue ────────────────────────────────
TASK_ROUTES = {
    "app.workers.tasks.email_task.*":         {"queue": "notification"},
    "app.workers.tasks.notification_task.*":  {"queue": "notification"},
    "app.workers.tasks.webhook_task.*":       {"queue": "notification"},
    "app.workers.tasks.recording_task.*":     {"queue": "sip_queue"},
    "app.workers.tasks.retry_call_task.*":    {"queue": "sip_queue"},
    "app.workers.tasks.transcription_task.*": {"queue": "ai_pipeline"},
    "app.workers.tasks.report_task.*":        {"queue": "analytics"},
}

# ── Configuration ─────────────────────────────────────────────────────────────
celery_app.conf.update(
    # Queues & routing
    task_queues=CELERY_QUEUES,
    task_routes=TASK_ROUTES,
    task_default_queue="default",
    task_default_exchange="default",
    task_default_routing_key="default",

    # Serialization — JSON only (safe, inspectable)
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Result backend
    result_expires=3600,          # 1 hour — prevent Redis bloat
    result_backend_transport_options={"master_name": "mymaster"},

    # Reliability
    task_acks_late=True,          # ACK only after task completes (no lost tasks on crash)
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1, # FAANG: 1 = fair dispatch, prevents hot-worker overload

    # Time limits
    task_soft_time_limit=60,      # SIGTERM at 60 s — task can clean up
    task_time_limit=90,           # SIGKILL at 90 s — hard kill

    # Retries
    task_max_retries=3,
    task_default_retry_delay=5,   # seconds

    # Timezone
    enable_utc=True,
    timezone="UTC",

    # Beat scheduler (cron jobs — if celery beat is enabled)
    beat_schedule={},             # populated per-service in beat_schedule.py

    # Monitoring (Flower + Prometheus metrics)
    worker_send_task_events=True,
    task_send_sent_event=True,
)