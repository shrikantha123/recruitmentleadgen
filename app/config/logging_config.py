"""
Logging configuration for the application.

This module sets up structured logging with file and console handlers.
Logs are written to both console and a rotating log file.
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

from app.config.settings import get_settings


def setup_logging(settings, sname: str = "recruitment_agent") -> logging.Logger:
    """
    Set up application logging with file and console handlers.

    Args:
        settings: Application settings instance
        sname: Logger name (default: "recruitment_agent")

    Returns:
        Configured logger instance.
    """


    # Ensure logs directory exists
    settings.logs_dir.mkdir(parents=True, exist_ok=True)

    # Create logger
    logger = logging.getLogger(sname)
    logger.setLevel(getattr(logging, settings.log_level))

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create formatters
    formatter = logging.Formatter(settings.log_format)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, settings.log_level))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler with rotation
    log_file = settings.logs_dir / f"{sname}.log"
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(getattr(logging, settings.log_level))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module.

    Args:
        name: Logger name (typically __name__ of the calling module)

    Returns:
        Logger instance.
    """
    return logging.getLogger(name)
