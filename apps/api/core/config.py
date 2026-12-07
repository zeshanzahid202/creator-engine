import os
from typing import List
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "UniEraX Creator Engine API"
    VERSION: str = "1.0.0-phase1"
    API_V1_STR: str = "/api/v1"
    
    # Environment
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "0123456789abcdef0123456789abcdef")
    
    # Server Ports & Host
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001"
    ]
    
    # Storage
    STORAGE_ROOT: str = os.getenv("STORAGE_LOCAL_ROOT", "./storage")
    STORAGE_UPLOADS: str = os.getenv("STORAGE_UPLOADS", "./storage/uploads")
    STORAGE_PREVIEWS: str = os.getenv("STORAGE_PREVIEWS", "./storage/previews")
    STORAGE_EXPORTS: str = os.getenv("STORAGE_EXPORTS", "./storage/exports")
    STORAGE_TEMPORARY: str = os.getenv("STORAGE_TEMPORARY", "./storage/temporary")
    
    # Local AI Engine Flags
    ENABLE_LOCAL_WHISPER: bool = os.getenv("ENABLE_LOCAL_WHISPER", "True").lower() in ("true", "1")
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "tiny.en")
    ENABLE_LOCAL_OLLAMA: bool = os.getenv("ENABLE_LOCAL_OLLAMA", "False").lower() in ("true", "1")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

settings = Settings()
