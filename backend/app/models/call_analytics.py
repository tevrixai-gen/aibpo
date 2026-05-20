import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

from clickhouse_sqlalchemy import engines, types
from sqlalchemy import Column
from app.core.clickhouse import ClickHouseBase


class CallAnalytics(ClickHouseBase):
    __tablename__ = "call_analytics"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(types.String)
    domain_id = Column(types.String)
    call_session_id = Column(types.String)
    provider_name = Column(types.String)
    call_duration = Column(types.Int32)
    llm_latency = Column(types.Float32)
    tts_latency = Column(types.Float32)
    stt_latency = Column(types.Float32)
    total_cost = Column(types.Float32)
    created_at = Column(types.DateTime)

    __table_args__ = (
        engines.MergeTree(
            order_by=("company_id", "created_at")
        ),
    )
