import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from core.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

class MySQLClient:
    """
    MySQL Database Client using SQLAlchemy and aiomysql.
    """
    def __init__(self):
        self.engine = create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            pool_pre_ping=True,
            pool_recycle=3600
        )
        self.async_session = sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    async def get_session(self) -> AsyncSession:
        async with self.async_session() as session:
            try:
                yield session
            finally:
                await session.close()

    async def check_connection(self):
        """Simple health check for the database."""
        try:
            async with self.engine.connect() as conn:
                await conn.execute("SELECT 1")
                return True, "Connected to MySQL successfully"
        except Exception as e:
            logger.error(f"MySQL connection error: {e}")
            return False, str(e)

mysql_client = MySQLClient()
