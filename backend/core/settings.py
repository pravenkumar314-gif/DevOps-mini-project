"""
Application configuration.

This module loads environment variables from the .env file
and provides them throughout the application.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    PROJECT_NAME: str
    APP_VERSION: str
    DEBUG: bool

    HOST: str
    PORT: int

    LOG_LEVEL: str

    UPLOAD_FOLDER: str
    PROCESSED_FOLDER: str
    CHUNK_FOLDER: str
    EMBEDDING_FOLDER: str

    VECTOR_DB_PATH: str

    

    # NVIDIA_API_KEY: str
    # NVIDIA_BASE_URL: str
    # NVIDIA_MODEL: str
    
    FREELLMAPI_BASE_URL:str
    FREELLMAPI_API_KEY:str
    FREELLMAPI_MODEL:str
    # OLLAMA_BASE_URL: str
    # OLLAMA_MODEL: str
    VECTOR_DB_PATH: str

    # GEMINI_API_KEY: str
    # GEMINI_BASE_URL: str
    # GEMINI_MODEL: str

    RESUME_COLLECTION: str = "resume_collection"
    JD_COLLECTION: str = "jd_collection"

    

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()
