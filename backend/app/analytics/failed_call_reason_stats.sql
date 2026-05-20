-- app/analytics/failed_call_reason_stats.sql

CREATE TABLE failed_call_reason_stats (
    stat_date Date,
    company_id UInt64,
    failure_reason String,
    total_failures UInt64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, stat_date, failure_reason);