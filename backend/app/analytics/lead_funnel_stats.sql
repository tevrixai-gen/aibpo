 -- app/analytics/lead_funnel_stats.sql

CREATE TABLE lead_funnel_stats (
    stat_date Date,
    company_id UInt64,
    campaign_id UInt64,
    total_leads UInt64,
    contacted UInt64,
    interested UInt64,
    converted UInt64,
    rejected UInt64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, campaign_id, stat_date);