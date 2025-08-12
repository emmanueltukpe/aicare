"""
Configuration management for AI CareBot backend.

This module handles all configuration settings for the application,
including environment variables, default values, and validation.
"""

from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application settings
    app_name: str = Field(default="AI CareBot", description="Application name")
    app_version: str = Field(
        default="0.1.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")

    # Server settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    reload: bool = Field(default=False, description="Auto-reload on changes")

    # CORS settings
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"],
        description="Allowed CORS origins"
    )

    # File paths
    data_dir: Path = Field(default=Path("../data"),
                           description="Data directory path")
    pdf_dir: Path = Field(default=Path("../data/pdfs"),
                          description="PDF storage directory")
    embeddings_dir: Path = Field(default=Path(
        "../data/embeddings"), description="Embeddings storage directory")
    chunks_dir: Path = Field(default=Path("../data/chunks"),
                             description="Text chunks storage directory")

    # Model settings
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence transformer model for embeddings"
    )
    llm_model: str = Field(
        default="microsoft/DialoGPT-medium",
        description="Language model for response generation"
    )

    # Vector database settings
    vector_db_index_file: str = Field(
        default="carebot_index.faiss",
        description="FAISS index filename"
    )
    max_chunk_size: int = Field(
        default=512, description="Maximum text chunk size")
    chunk_overlap: int = Field(default=50, description="Text chunk overlap")

    # API settings
    max_file_size: int = Field(
        default=10 * 1024 * 1024, description="Maximum file upload size (10MB)")
    max_query_length: int = Field(
        default=500, description="Maximum query length")

    # Logging settings
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings instance."""
    return settings


def create_directories() -> None:
    """Create necessary directories if they don't exist."""
    directories = [
        settings.data_dir,
        settings.pdf_dir,
        settings.embeddings_dir,
        settings.chunks_dir,
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


# Create directories on import
create_directories()
