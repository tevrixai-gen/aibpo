CREATE TABLE campaign_conversion_stats (
    company_id UInt64,
    campaign_id UInt64,
    total_leads UInt64,
    contacted UInt64,
    converted UInt64,
    failed UInt64,
    stat_date Date
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(stat_date)
ORDER BY (company_id, campaign_id, stat_date);