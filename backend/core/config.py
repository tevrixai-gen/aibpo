from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
import urllib.parse

class Settings(BaseSettings):
    # Core Application Settings
    APP_NAME: str = "Voice AI Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Sarvam AI API Keys (STT, TTS, Translate)
    SARVAM_API_KEY: str
    SARVAM_STT_URL: str = "wss://api.sarvam.ai/speech-to-text-translate/stream"
    SARVAM_TTS_URL: str = "https://api.sarvam.ai/text-to-speech-stream"
    
    # LLM Providers
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    LLM_PRIMARY_MODEL: str = "gemini-1.5-pro-latest"
    LLM_FAST_MODEL: str = "gemini-1.5-flash-latest"
    
    # Pinecone (RAG)
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_INDEX_NAME: str = "bpo"
    PINECONE_ENVIRONMENT: str = "us-east-1-gcp"
    PINECONE_DIMENSION: int = 3072
    PINECONE_METRIC: str = "cosine"
    
    # BPO Persona
    BPO_PERSONA_NAME: str = "Anjali"
    BPO_PERSONA_PROMPT: str = ""

    # Infrastructure
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    
    # Database (MySQL)
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "ai_bpo"
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    
    @property
    def DATABASE_URL(self) -> str:
        encoded_password = urllib.parse.quote_plus(self.DB_PASSWORD)
        return f"mysql+aiomysql://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # Local AI Model Paths
    INTENT_MODEL_PATH: str = "ai_models/intent_model.onnx"
    SENTIMENT_MODEL_PATH: str = "ai_models/sentiment_model.onnx"
    VAD_MODEL_PATH: str = "ai_models/vad_model.onnx"
    
    # Thresholds & Constraints
    SENTIMENT_UPDATE_INTERVAL_MS: int = 500
    LATENCY_TARGET_MS: int = 400
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
