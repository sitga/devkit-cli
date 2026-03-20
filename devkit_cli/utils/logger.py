"""
Logger Module

This module provides logging functionality with colored output support.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
from rich.console import Console

console = Console()

LOG_DIR = Path.home() / ".devkit" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support for different log levels."""

    COLORS = {
        "DEBUG": "dim",
        "INFO": "blue",
        "WARNING": "yellow",
        "ERROR": "red",
        "CRITICAL": "bold red",
    }

    def format(self, record: logging.LogRecord) -> str:
        log_message = super().format(record)
        color = self.COLORS.get(record.levelname, "white")
        return f"[{color}]{log_message}[/{color}]"


def setup_logger(
    name: str = "devkit",
    level: int = logging.INFO,
    log_to_file: bool = True,
) -> logging.Logger:
    """
    Setup and configure a logger instance.

    Args:
        name: Logger name
        level: Logging level
        log_to_file: Whether to log to file

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = ColoredFormatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    if log_to_file:
        log_file = LOG_DIR / f"devkit_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


_logger: Optional[logging.Logger] = None


def get_logger() -> logging.Logger:
    """
    Get the global logger instance.

    Returns:
        Global logger instance
    """
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger
