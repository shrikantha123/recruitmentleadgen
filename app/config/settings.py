"""
Application settings and configuration management.

This module loads configuration from environment variables and provides
validated settings using Pydantic. All sensitive data should be stored in
environment variables, not in code.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


# Load environment variables from .env file in the project root
ENV_FILE = Path(__file__).parent.parent.parent / ".env"
load_dotenv(ENV_FILE)


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    All fields are validated at startup. Missing required fields will
    raise a ValidationError with clear error messages.
    """

    # Project paths
    project_root: Path = Field(default=Path(__file__).parent.parent.parent)
    data_dir: Path = Field(default=Path(__file__).parent.parent.parent / "data")
    logs_dir: Path = Field(default=Path(__file__).parent.parent.parent / "logs")

    # Apify Configuration
    apify_api_token: Optional[str] = Field(
        default=None,
        description="Apify API token for actor execution"
    )

    # Mindcase Configuration
    mindcase_api_key: Optional[str] = Field(
        default=None,
        description="Mindcase API key for data retrieval"
    )
    database_url: str = Field(
        ...,
        description="SQLAlchemy async database connection URL"
    )

    # Google Sheets Configuration
    google_sheets_spreadsheet_id: Optional[str] = Field(
        default=None,
        description="Google Sheets spreadsheet ID for lead exports"
    )
    google_credentials_path: Optional[str] = Field(
        default=None,
        description="Path to Google Service Account credentials JSON file"
    )

    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format"
    )

    # Provider Configuration
    naukri_max_results: int = Field(
        default=100,
        description="Maximum results per Naukri job search"
    )
    linkedin_max_results: int = Field(
        default=100,
        description="Maximum results per LinkedIn job search"
    )
    leads_finder_max_results: int = Field(
        default=100,
        description="Maximum leads per Leads Finder search"
    )

    # Funding Pipeline Configuration
    funding_min_total_raised: Optional[int] = Field(
        default=None,
        description="Minimum total raised in USD for funding pipeline"
    )
    funding_status_filter: Optional[str] = Field(
        default="live",
        description="Filter by company status (live, acquired, shut_down, listed)"
    )

    # Hiring Pipeline Configuration
    hiring_date_posted_days: int = Field(
        default=7,
        description="Filter jobs posted within this many days"
    )
    hiring_posted_by: str = Field(
        default="Company",
        description="Filter by posting type (Company, Consultant, Both)"
    )

    # Pipeline Configuration
    retry_max_attempts: int = Field(
        default=3,
        description="Maximum retry attempts for transient errors"
    )
    retry_base_delay: float = Field(
        default=2.0,
        description="Base delay for exponential backoff in seconds"
    )
    retry_max_delay: float = Field(
        default=30.0,
        description="Maximum delay for exponential backoff in seconds"
    )
    mindcase_founder_chunk_size: int = Field(
        default=50,
        description="Chunk size for Mindcase founder API calls"
    )
    enrich_skip_days: int = Field(
        default=30,
        description="Skip enrichment for companies enriched within this many days"
    )
    enrich_concurrency: int = Field(
        default=5,
        description="Maximum concurrent enrichment requests"
    )
    db_batch_size: int = Field(
        default=200,
        description="Batch size for database inserts"
    )

   

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate that log_level is a valid logging level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(
                f"log_level must be one of {valid_levels}, got '{v}'"
            )
        return v.upper()

    @field_validator("hiring_posted_by")
    @classmethod
    def validate_posted_by(cls, v: str) -> str:
        """Validate that posted_by is a valid option."""
        valid_options = ["Company", "Consultant", "Both"]
        if v not in valid_options:
            raise ValueError(
                f"hiring_posted_by must be one of {valid_options}, got '{v}'"
            )
        return v

    def ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories for data organization
        (self.data_dir / "raw" / "funding").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "raw" / "hiring").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "processed" / "funding").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "processed" / "hiring").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "failed").mkdir(parents=True, exist_ok=True)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Get the global settings instance.

    This function provides a clean interface for accessing settings
    throughout the application.

    Returns:
        Settings: The global settings instance.
    """
    return settings
