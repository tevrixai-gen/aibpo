-- app/analytics/webhook_failure_stats.sql

CREATE TABLE webhook_failure_stats (
    stat_date Date,
    company_id UInt64,
    event_name String,
    total_attempts UInt64,
    total_failures UInt64,
    avg_response_time Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, stat_date, event_name);