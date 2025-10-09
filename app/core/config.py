from pydantic import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Semantic Document Summarizer"
    
    # Model Settings
    MODEL_NAME: str = "facebook/bart-large-cnn"
    MODEL_PATH: str = "models/"
    USE_ONNX: bool = True
    MAX_LENGTH: int = 150
    MIN_LENGTH: int = 50
    
    # Database Settings
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "summarizer_db"
    
    # Redis Settings (for rate limiting)
    REDIS_URL: str = "redis://localhost:6379"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()