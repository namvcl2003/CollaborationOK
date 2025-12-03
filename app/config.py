from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # File Storage
    FILE_STORAGE_PATH: str
    MAX_FILE_SIZE_MB: int = 50
    ALLOWED_FILE_EXTENSIONS: str = ".docx,.xlsx,.pptx,.doc,.xls,.ppt"
    
    # Collabora
    COLLABORA_SERVER_URL: str
    COLLABORA_WOPI_URL: str
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Document Collaboration System"

    # Email Configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "Document Collaboration System"
    ENABLE_EMAIL_NOTIFICATIONS: bool = True

    # Timezone
    TIMEZONE: str = "Asia/Ho_Chi_Minh"  # Vietnam timezone (UTC+7)

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()