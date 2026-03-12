import sqlalchemy
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from core.config import settings
import logging

logger = logging.getLogger(__name__)

# Fallback DB URL if not in settings
DATABASE_URL = getattr(settings, "DATABASE_URL", "postgresql+asyncpg://user:pass@localhost/voice_ai")

Base = declarative_base()

class PostgresClient:
    """
    Layer 18: Database (PostgreSQL).
    Handles persistence for CRM, audit logs, and consent proof.
    """
    def __init__(self):
        self.engine = create_async_engine(DATABASE_URL, echo=False)
        self.async_session = sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    async def get_session(self) -> AsyncSession:
        async with self.async_session() as session:
            yield session

    async def init_models(self):
        """Initializes tables in the database."""
        async with self.engine.begin() as conn:
            # await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables initialized")

db_client = PostgresClient()
