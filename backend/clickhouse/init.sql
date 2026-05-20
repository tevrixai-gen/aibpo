-- ClickHouse initialization script
-- Runs automatically on first container start via docker-entrypoint-initdb.d

-- ─────────────────────────────────────────────────────────────────────────────
-- 1. call_events  (high-volume, append-only, ordered by company + time)
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS call_events
(
    call_id      String,
    company_id   String          DEFAULT '',
    event_type   String,
    payload      String,
    inserted_at  DateTime        DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(inserted_at)
ORDER BY (company_id, inserted_at, call_id)
TTL inserted_at + INTERVAL 90 DAY;   -- auto-purge after 90 days to save cost


-- ─────────────────────────────────────────────────────────────────────────────
-- 2. ai_model_logs  (LLM usage — cost tracking per token)
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ai_model_logs
(
    call_id      String,
    company_id   String          DEFAULT '',
    model_name   String,
    prompt_tokens    UInt32      DEFAULT 0,
    response_tokens  UInt32      DEFAULT 0,
    cost_usd     Float64         DEFAULT 0.0,
    latency_ms   UInt32          DEFAULT 0,
    inserted_at  DateTime        DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(inserted_at)
ORDER BY (company_id, inserted_at)
TTL inserted_at + INTERVAL 180 DAY;


-- ─────────────────────────────────────────────────────────────────────────────
-- 3. webhook_logs
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS webhook_logs
(
    company_id   String,
    webhook_url  String,
    event_type   String,
    status_code  UInt16,
    response_ms  UInt32          DEFAULT 0,
    payload      String,
    inserted_at  DateTime        DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(inserted_at)
ORDER BY (company_id, inserted_at)
TTL inserted_at + INTERVAL 60 DAY;


-- ─────────────────────────────────────────────────────────────────────────────
-- 4. sms_logs
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sms_logs
(
    company_id   String,
    to_number    String,
    from_number  String,
    message      String,
    provider     String,
    status       String,
    inserted_at  DateTime        DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(inserted_at)
ORDER BY (company_id, inserted_at)
TTL inserted_at + INTERVAL 60 DAY;
