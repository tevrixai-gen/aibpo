-- app/analytics/company_agent_performance.sql

CREATE TABLE company_agent_performance (
    stat_date Date,
    company_id UInt64,
    agent_id UInt64,
    total_calls UInt64,
    answered_calls UInt64,
    failed_calls UInt64,
    avg_call_duration Float64,
    avg_customer_rating Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, agent_id, stat_date);