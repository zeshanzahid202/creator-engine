import os
from typing import List
from pydantic import BaseModel, Field

class Settings(BaseModel):
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "UniEraX Creator Engine API")
    VERSION: str = os.getenv("VERSION", "1.0.0-phase2")
    API_V1_STR: str = "/api/v1"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "0123456789abcdef0123456789abcdef")

    # Bindings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        orig.strip()
        for orig in os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001"
        ).split(",")
        if orig.strip()
    ]

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./storage/unierax.db"
    )

    # Supabase Auth
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_PUBLISHABLE_KEY: str = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    # Storage Paths
    MEDIA_STORAGE_ROOT: str = os.getenv("MEDIA_STORAGE_ROOT", "./storage")
    STORAGE_UPLOADS: str = os.getenv("STORAGE_UPLOADS", "./storage/uploads")
    STORAGE_PREVIEWS: str = os.getenv("STORAGE_PREVIEWS", "./storage/previews")
    STORAGE_EXPORTS: str = os.getenv("STORAGE_EXPORTS", "./storage/exports")
    STORAGE_TEMPORARY: str = os.getenv("STORAGE_TEMPORARY", "./storage/temporary")

    # Rate Limiting & Auth
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
    AUTH_ALLOW_LOCAL_DEV_BYPASS: bool = os.getenv("AUTH_ALLOW_LOCAL_DEV_BYPASS", "true").lower() in ("true", "1")

settings = Settings()
