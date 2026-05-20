# app/db/base.py

from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """
    Unified Base class for all SQLAlchemy models.
    Used for model registration and Alembic discovery.
    """
    pass

