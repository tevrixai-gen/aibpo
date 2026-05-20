CREATE TABLE hourly_call_stats (
    date Date,
    hour UInt8,
    company_id UInt64,
    total_calls UInt64,
    answered_calls UInt64,
    failed_calls UInt64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (company_id, date, hour);