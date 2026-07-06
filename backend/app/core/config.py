from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "GetYourHike"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database (PostgreSQL via Django ORM)
    DATABASE_URL: str = "postgresql://getyourhike:getyourhike@db:5432/getyourhike"
    DB_NAME: str = "getyourhike"
    DB_USER: str = "getyourhike"
    DB_PASSWORD: str = "getyourhike"
    DB_HOST: str = "db"
    DB_PORT: int = 5432

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

    # AI / LLM
    OPENAI_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None          # Free alternative to OpenAI
    LLM_PROVIDER: str = "groq"                  # "openai" or "groq"
    # LLM_MODEL: str = "llama3-8b-8192"           # Groq model (fast + free tier)
    LLM_MODEL: str = "llama-3.1-8b-instant"
    OPENAI_MODEL: str = "gpt-3.5-turbo"

    # RAG / Vector DB
    CHROMA_PERSIST_DIR: str = "/app/data/chroma"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"  # Local, no API needed
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 50
    RAG_TOP_K: int = 5

    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()