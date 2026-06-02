"""
Application configuration using Pydantic Settings
"""
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from typing import List, Union
import secrets


class Settings(BaseSettings):
    # App settings
    PROJECT_NAME: str = "Intelligent Inventory Management System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    ALGORITHM: str = "HS256"

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = []

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Trusted hosts
    ALLOWED_HOSTS: List[str] = ["*"]

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost/inventory_db",
        env="DATABASE_URL"
    )

    # Redis (for caching, WebSocket, Celery)
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # Celery Configuration
    CELERY_BROKER_URL: str = Field(
        default="redis://localhost:6379/1", env="CELERY_BROKER_URL"
    )
    CELERY_RESULT_BACKEND: str = Field(
        default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND"
    )

    # ML Settings
    ML_MODEL_PATH: str = Field(default="./ml_models", env="ML_MODEL_PATH")
    ML_ENABLE_ENSEMBLE: bool = True
    ML_AUTO_SELECT_MODEL: bool = True
    ML_PREDICTION_HORIZON_DAYS: int = 30

    # Notification Settings
    SMTP_TLS: bool = True
    SMTP_PORT: int = 587
    SMTP_HOST: str = ""
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAILS_FROM_EMAIL: str = ""
    EMAILS_FROM_NAME: str = ""

    # AWS Settings (for deployment)
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = ""

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds

    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()