import os

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings"""

    # Audio processing folders
    AUDIO_RECORDINGS_FOLDER: str = "audio_recordings"
    AUDIO_CHUNKS_FOLDER: str = "audio_chunks"

    # Processing settings
    CHUNK_DURATION_SECONDS: int = 10

    # AI server configuration
    AI_SERVER_URL: str = "http://localhost:8000/analyze"

    # Security
    ENCRYPTION_PASSWORD: str = "scamshield_password"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
