CREATE TABLE daily_call_stats (
    date Date,
    company_id UInt64,
    total_calls UInt64,
    answered_calls UInt64,
    failed_calls UInt64,
    avg_duration Float64,
    total_cost Float64
)
ENGINE = SummingMergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (company_id, date);