import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # App Config
    APP_NAME: str = "Candidate Screening System"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/candidate_screening",
        validation_alias="DATABASE_URL"
    )
    
    # LLM Services
    ANTHROPIC_API_KEY: str = Field(default="", validation_alias="ANTHROPIC_API_KEY")
    CLAUDE_MODEL: str = "claude-3-5-sonnet-20241022"
    
    # Vector DB & Storage
    CHROMA_PERSIST_DIR: str = Field(default="./chroma_db", validation_alias="CHROMA_PERSIST_DIR")
    KNOWLEDGE_BASE_DIR: str = Field(default="../data/knowledge_base", validation_alias="KNOWLEDGE_BASE_DIR")
    UPLOAD_DIR: str = Field(default="./uploads", validation_alias="UPLOAD_DIR")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.KNOWLEDGE_BASE_DIR, exist_ok=True)
