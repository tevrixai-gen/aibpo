# models/plan_feature.py
#
# FIX 8 — Plan Features (key-value pairs per plan)
# --------------------------------------------------
# Replaces hard-coded boolean columns on the Plan for extensibility.
# Example rows:
#   plan_id = <pro_id>, feature_name = "call_recording", feature_value = "unlimited"
#   plan_id = <pro_id>, feature_name = "api_access",     feature_value = "true"
#
# Back-reference: Plan.features → list[PlanFeature]

import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class PlanFeature(Base):
    __tablename__ = "plan_features"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    plan_id = Column(
        UUID(as_uuid=True),
        ForeignKey("plans.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Feature identifier (use slugs: "call_recording", "multi_language", ...)
    feature_name = Column(String(255), nullable=False)

    # Human-readable value ("true", "unlimited", "5 GB", "priority")
    feature_value = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    plan = relationship("Plan", back_populates="features")

    __table_args__ = (
        # Each feature name must be unique per plan
        UniqueConstraint("plan_id", "feature_name", name="uq_plan_feature"),
        Index("idx_plan_features_plan_id", "plan_id"),
    )
