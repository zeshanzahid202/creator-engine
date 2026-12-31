import os
from typing import List, Set
from pydantic import BaseModel, Field

_KNOWN_INSECURE_SECRETS: Set[str] = {
    "",
    "0123456789abcdef0123456789abcdef",
    "changeme",
    "secret",
    "dev-secret",
}


class Settings(BaseModel):
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "UniEraX Creator Engine API")
    VERSION: str = os.getenv("VERSION", "1.0.0-phase2")
    API_V1_STR: str = "/api/v1"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    AUTH_ISSUER: str = os.getenv("AUTH_ISSUER", "unierax-creator-engine")
    AUTH_AUDIENCE: str = os.getenv("AUTH_AUDIENCE", "authenticated")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    ALLOW_PUBLIC_REGISTRATION: bool = Field(
        default_factory=lambda: os.getenv("ALLOW_PUBLIC_REGISTRATION", "false").lower() in ("true", "1")
    )

    # Bindings (localhost default for pre-acquisition security)
    API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))

    # CORS (explicit included surfaces only: Website :3000 and Studio :3002)
    ALLOWED_ORIGINS: List[str] = [
        orig.strip()
        for orig in os.getenv(
            "ALLOWED_ORIGINS",
            "http://localhost:3000,http://localhost:3002,http://127.0.0.1:3000,http://127.0.0.1:3002",
        ).split(",")
        if orig.strip()
    ]
    CORS_ORIGIN_REGEX: str = os.getenv("CORS_ORIGIN_REGEX", "")

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./storage/unierax.db",
    )

    # Supabase Auth (optional external HS256 secret when explicitly configured)
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_PUBLISHABLE_KEY: str = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
    SUPABASE_JWT_SECRET: str = os.getenv("SUPABASE_JWT_SECRET", "")

    # Storage Paths
    MEDIA_STORAGE_ROOT: str = os.getenv("MEDIA_STORAGE_ROOT", "./storage")
    STORAGE_UPLOADS: str = os.getenv("STORAGE_UPLOADS", "./storage/uploads")
    STORAGE_PREVIEWS: str = os.getenv("STORAGE_PREVIEWS", "./storage/previews")
    STORAGE_EXPORTS: str = os.getenv("STORAGE_EXPORTS", "./storage/exports")
    STORAGE_TEMPORARY: str = os.getenv("STORAGE_TEMPORARY", "./storage/temporary")

    # Media Runtime Configuration (configurable paths & commercial codec policy)
    FFMPEG_PATH: str = os.getenv("FFMPEG_PATH", "")
    FFPROBE_PATH: str = os.getenv("FFPROBE_PATH", "")
    MEDIA_VIDEO_CODEC: str = os.getenv("MEDIA_VIDEO_CODEC", os.getenv("VIDEO_CODEC", "auto"))
    MEDIA_AUDIO_CODEC: str = os.getenv("MEDIA_AUDIO_CODEC", os.getenv("AUDIO_CODEC", "auto"))
    MEDIA_ALLOW_GPL_CODECS: bool = os.getenv("MEDIA_ALLOW_GPL_CODECS", "false").lower() in ("true", "1")
    MEDIA_REQUIRE_LGPL: bool = os.getenv("MEDIA_REQUIRE_LGPL", "false").lower() in ("true", "1")

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
    AUTH_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("AUTH_RATE_LIMIT_PER_MINUTE", "10"))

    def validate_auth_config(self) -> str:
        """Validates signing secret configuration and fails closed on missing/weak defaults."""
        secret = (os.getenv("SECRET_KEY") or self.SECRET_KEY or "").strip()
        if secret in _KNOWN_INSECURE_SECRETS or len(secret) < 32:
            raise RuntimeError(
                "Authentication misconfigured: SECRET_KEY must be at least 32 characters and not a default placeholder."
            )
        return secret


settings = Settings()
