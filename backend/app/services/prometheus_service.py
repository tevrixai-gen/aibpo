from prometheus_client import Counter, Gauge, Histogram

ACTIVE_CALLS = Gauge("active_calls", "Number of active calls")
FAILED_PROVIDER_REQUESTS = Counter("failed_provider_requests", "Failed SIP provider requests")
CALL_DURATION = Histogram("call_duration_seconds", "Call duration in seconds")
LLM_LATENCY = Histogram("llm_latency_seconds", "LLM latency in seconds")
TTS_LATENCY = Histogram("tts_latency_seconds", "TTS latency in seconds")
STT_LATENCY = Histogram("stt_latency_seconds", "STT latency in seconds")
QUEUE_SIZE = Gauge("queue_size", "Current queue size")
WORKER_USAGE = Gauge("worker_usage", "Current worker usage")

# app/services/prometheus_service.py

class PrometheusService:

    @staticmethod
    def collect_metrics(db):
        total_workers = db.query(WorkerNode).count()
        healthy_workers = db.query(WorkerNode).filter(
            WorkerNode.health_status == "healthy"
        ).count()

        total_active_calls = db.query(ActiveCall).count()

        return {
            "total_workers": total_workers,
            "healthy_workers": healthy_workers,
            "total_active_calls": total_active_calls
        }