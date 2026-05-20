-- app/analytics/ai_usage_stats.sql

CREATE TABLE ai_usage_stats (
    stat_date Date,
    company_id UInt64,
    ai_agent_id UInt64,
    total_sessions UInt64,
    total_turns UInt64,
    total_tokens UInt64,
    avg_response_time Float64,
    total_cost Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, ai_agent_id, stat_date);