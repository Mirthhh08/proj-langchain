from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Database
    database_url: str
    test_database_url: Optional[str] = None
    
    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    
    # File Upload
    max_upload_size: int = 50 * 1024 * 1024  # 50MB
    upload_path: str = "./uploads/papers/"
    allowed_extensions: List[str] = ["pdf", "doc", "docx"]
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Email
    smtp_server: Optional[str] = None
    smtp_port: Optional[int] = 587
    email_username: Optional[str] = None
    email_password: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings()
