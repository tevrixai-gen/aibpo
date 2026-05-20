# app/db/read_replica.py

from sqlalchemy import create_engine
from app.core.config import settings

read_replica_engine = create_engine(
    settings.READ_REPLICA_DATABASE_URL,
    pool_size=30,
    max_overflow=50,
    pool_pre_ping=True
)