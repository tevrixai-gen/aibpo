"""
app/monitoring/metrics.py
==========================
FAANG-Level Custom Prometheus Metrics

Exposes real-time call pipeline metrics for Grafana dashboards.
All metrics are per-company, per-region labelled for multi-tenant observability.

Collected metrics:
  - active_calls_total          → gauge, concurrent active calls
  - call_e2e_latency_ms         → histogram, full pipeline latency
  - stt_latency_ms              → histogram, Deepgram STT latency
  - llm_ttft_ms                 → histogram, LLM time-to-first-token
  - tts_ttfb_ms                 → histogram, TTS time-to-first-byte
  - barge_in_total              → counter, user interruptions
  - call_errors_total           → counter, pipeline errors by type
  - ai_worker_queue_depth       → gauge, Kafka consumer lag
  - did_cache_hits_total        → counter, Redis DID lookup hits
  - did_cache_misses_total      → counter, Redis DID lookup misses
"""

from prometheus_client import (
    Counter, Gauge, Histogram, CollectorRegistry, REGISTRY
)

# ── Latency Histograms ─────────────────────────────────────────────────────
# Buckets tuned for voice: 50ms to 2000ms
VOICE_LATENCY_BUCKETS = (50, 100, 150, 200, 300, 400, 500, 700, 900, 1200, 1500, 2000)

call_e2e_latency = Histogram(
    "aibpo_call_e2e_latency_ms",
    "End-to-end call turn latency in milliseconds (VAD→STT→LLM→TTS→audio out)",
    labelnames=["company_id", "region"],
    buckets=VOICE_LATENCY_BUCKETS,
)

stt_latency = Histogram(
    "aibpo_stt_latency_ms",
    "Deepgram STT transcription latency in milliseconds",
    labelnames=["company_id", "model"],
    buckets=(50, 100, 150, 200, 250, 300, 400, 500, 750, 1000),
)

llm_ttft = Histogram(
    "aibpo_llm_ttft_ms",
    "LLM time-to-first-token in milliseconds",
    labelnames=["company_id", "model"],
    buckets=(100, 200, 300, 400, 500, 600, 750, 1000, 1500, 2000),
)

tts_ttfb = Histogram(
    "aibpo_tts_ttfb_ms",
    "TTS time-to-first-byte in milliseconds",
    labelnames=["company_id", "voice"],
    buckets=(30, 50, 80, 100, 120, 150, 200, 300, 500),
)

# ── Call Gauges ────────────────────────────────────────────────────────────
active_calls = Gauge(
    "aibpo_active_calls_total",
    "Number of currently active concurrent calls",
    labelnames=["company_id", "region"],
)

ai_worker_queue_depth = Gauge(
    "aibpo_ai_worker_queue_depth",
    "Kafka consumer lag for ai_worker_dispatch topic",
    labelnames=["consumer_group"],
)

# ── Counters ───────────────────────────────────────────────────────────────
calls_initiated = Counter(
    "aibpo_calls_initiated_total",
    "Total calls initiated via Exotel webhook",
    labelnames=["company_id", "did"],
)

calls_completed = Counter(
    "aibpo_calls_completed_total",
    "Total calls completed successfully",
    labelnames=["company_id", "status"],
)

barge_in_events = Counter(
    "aibpo_barge_in_total",
    "Total barge-in (user interruption) events",
    labelnames=["company_id"],
)

call_errors = Counter(
    "aibpo_call_errors_total",
    "Total call pipeline errors by type",
    labelnames=["company_id", "error_type"],
)

did_cache_hits = Counter(
    "aibpo_did_cache_hits_total",
    "Redis DID lookup cache hits",
)

did_cache_misses = Counter(
    "aibpo_did_cache_misses_total",
    "Redis DID lookup cache misses (fallback used)",
)

stt_empty_results = Counter(
    "aibpo_stt_empty_results_total",
    "STT returned empty transcript (silence/noise frames)",
    labelnames=["company_id"],
)

llm_fallbacks = Counter(
    "aibpo_llm_fallbacks_total",
    "LLM fallback activations (primary model failed)",
    labelnames=["primary_model", "fallback_model"],
)


# ── Helper context managers ────────────────────────────────────────────────

class track_latency:
    """
    Context manager that records elapsed time into a Histogram.

    Usage:
        with track_latency(stt_latency, company_id="abc", model="nova-2"):
            result = await deepgram_transcribe(audio)
    """
    def __init__(self, histogram: Histogram, **labels):
        self._hist   = histogram
        self._labels = labels
        self._start  = None

    def __enter__(self):
        import time
        self._start = time.monotonic()
        return self

    def __exit__(self, *_):
        import time
        elapsed_ms = (time.monotonic() - self._start) * 1000
        self._hist.labels(**self._labels).observe(elapsed_ms)
