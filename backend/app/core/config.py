from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import Optional
import os


class Settings(BaseSettings):
    # ── App Config ──────────────────────────────────────────────
    APP_NAME: str = Field(default="AI_BPO_PLATFORM")
    APP_ENV: str = Field(default="development")
    DEBUG: bool = Field(default=False)
    SECRET_KEY: str = Field(...)  # Required
    JWT_SECRET_KEY: str = Field(...)  # Required
    ALGORITHM: str = Field(default="HS256")

    # ── PostgreSQL ──────────────────────────────────────────────
    POSTGRES_HOST: str = Field(default="localhost")
    POSTGRES_PORT: int = Field(default=5432)
    POSTGRES_DB: str = Field(default="aibpo")
    POSTGRES_USER: str = Field(...)  # Required
    POSTGRES_PASSWORD: str = Field(...)  # Required

    DATABASE_URL: str = Field(...)  # Required: postgresql+asyncpg://...
    DATABASE_SYNC_URL: str = Field(...)  # Required: postgresql://...

    # ── Redis ───────────────────────────────────────────────────
    REDIS_HOST: str = Field(default="localhost")
    REDIS_PORT: int = Field(default=6379)
    REDIS_DB: int = Field(default=0)
    REDIS_PASSWORD: Optional[str] = Field(default=None)

    REDIS_DB_CACHE: int = Field(default=0)
    REDIS_DB_QUEUE: int = Field(default=1)
    REDIS_DB_LIVE_CALLS: int = Field(default=2)
    REDIS_DB_RATE_LIMIT: int = Field(default=3)
    REDIS_DB_ANALYTICS: int = Field(default=4)
    REDIS_DB_LOCKS: int = Field(default=5)

    CACHE_TTL_SECONDS: int = Field(default=3600)
    ACTIVE_CALL_TTL_SECONDS: int = Field(default=7200)

    # ── Kafka ───────────────────────────────────────────────────
    KAFKA_BOOTSTRAP_SERVERS: str = Field(default="localhost:9092")

    # ── ClickHouse ──────────────────────────────────────────────
    CLICKHOUSE_HOST: str = Field(default="localhost")
    CLICKHOUSE_PORT: int = Field(default=9000)
    CLICKHOUSE_USER: str = Field(default="default")
    CLICKHOUSE_PASSWORD: str = Field(default="")
    CLICKHOUSE_DATABASE: str = Field(default="default")

    # ── AI / LLM ────────────────────────────────────────────────
    OPENAI_API_KEY: Optional[str] = Field(default=None)
    GROQ_API_KEY: Optional[str] = Field(default=None)
    
    OPENAI_MODEL: str = Field(default="gpt-4o-mini")
    OPENAI_FALLBACK_MODEL: str = Field(default="gpt-4o")
    OPENAI_EMBEDDING_MODEL: str = Field(default="text-embedding-3-small")
    OPENAI_TEMPERATURE: float = Field(default=0.6)
    OPENAI_MAX_TOKENS: int = Field(default=300)
    
    LLM_REQUEST_TIMEOUT: int = Field(default=5)
    LLM_MAX_RETRIES: int = Field(default=3)

    # ── RAG Config ──────────────────────────────────────────────
    RAG_TOP_K: int = Field(default=3)
    RAG_SIMILARITY_THRESHOLD: float = Field(default=0.75)

    # ── Voice / Telecom ─────────────────────────────────────────
    DEEPGRAM_API_KEY: Optional[str] = Field(default=None)
    TWILIO_ACCOUNT_SID: Optional[str] = Field(default=None)
    TWILIO_AUTH_TOKEN: Optional[str] = Field(default=None)
    TWILIO_WSS_URL: str = Field(default="wss://your-domain.com/api/v1/calls/ws/media-stream")

    # ── Storage (MinIO/S3) ──────────────────────────────────────
    MINIO_ENDPOINT: str = Field(default="localhost:9000")
    MINIO_ACCESS_KEY: str = Field(default="minioadmin")
    MINIO_SECRET_KEY: str = Field(default="minioadmin")
    MINIO_BUCKET: str = Field(default="company-documents")
    MINIO_USE_SSL: bool = Field(default=False)
    MINIO_REGION: str = Field(default="us-east-1")
    STORAGE_CDN_URL: Optional[str] = Field(default=None)

    # ── System Governors ────────────────────────────────────────
    MAX_CONCURRENT_CALLS: int = Field(default=1000)
    CPU_LOAD_SHED_THRESHOLD: float = Field(default=85.0)
    LATENCY_TIMEOUT_SECONDS: float = Field(default=2.0)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
        case_sensitive = True

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, v):
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes")
        return bool(v)


# Load settings with .env file
_env_file_path = os.path.join(os.path.dirname(__file__), "../../.env")
if os.path.exists(_env_file_path):
    settings = Settings(_env_file=_env_file_path)
else:
    settings = Settings()
