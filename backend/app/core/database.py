"""
Dual-engine database module.

 - sync_engine / SessionLocal  → used by sync services (call_service, etc.)
 - async_engine / AsyncSessionLocal → used by async FastAPI routes via Depends(get_async_db)

Import convention:
    from app.core.database import SessionLocal, get_async_db
"""
import logging
from tenacity import retry, stop_after_attempt, wait_fixed
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import settings

logger = logging.getLogger(__name__)

# ── Sync engine (psycopg2) ──────────────────────────────────────────────────
sync_engine = create_engine(
    settings.DATABASE_SYNC_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=1800,
)
SessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


def get_db():
    """Sync dependency for FastAPI routes that use Depends(get_db)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Async engine (asyncpg) ──────────────────────────────────────────────────
async_engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=False,
)
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_async_db():
    """Async dependency for FastAPI routes that use Depends(get_async_db)."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@retry(stop=stop_after_attempt(10), wait=wait_fixed(2))
def verify_db_connection():
    """Verify sync database connectivity with retries."""
    try:
        with sync_engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
        logger.info("[Postgres] Database connectivity verified.")
    except Exception as e:
        logger.error(f"[Postgres] Database connection failed, retrying... {e}")
        raise