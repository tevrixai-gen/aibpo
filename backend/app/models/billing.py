from sqlalchemy import Column, String, Integer, Float
from app.db.base import Base

class BillingUsage(Base):
    __tablename__ = "billing_usage"

    id = Column(String, primary_key=True)
    company_id = Column(String)
    minutes_used = Column(Integer)
    tokens_used = Column(Integer)
    cost = Column(Float)
