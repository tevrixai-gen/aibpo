# app/db/postgres.py

from sqlalchemy import create_engine
from app.core.config import settings

postgres_engine = create_engine(
    settings.DATABASE_URL,
    pool_size=50,
    max_overflow=100,
    pool_pre_ping=True,
    pool_recycle=3600
)