import logging
import sys
import os
from typing import Optional


def _get_log_level() -> int:
    """Convert environment LOG_LEVEL to logging level constant"""
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }
    return level_map.get(os.getenv('LOG_LEVEL', 'INFO').upper(), logging.INFO)


def setup_logger(name: str = "extranet", level: Optional[int] = None) -> logging.Logger:
    """
    Creates and configures a logger with a consistent format

    Args:
        name: Logger name (usually __name__)
        level: Optional override for log level (will use LOG_LEVEL env var if None)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handlers
    if not logger.hasHandlers():
        # Set level from parameter or environment variable
        logger.setLevel(level if level is not None else _get_log_level())

        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Optional file handler
        if log_file := os.getenv("LOG_FILE"):
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger
