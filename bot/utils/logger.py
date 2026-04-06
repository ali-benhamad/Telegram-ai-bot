"""
Structured logging configuration.

Provides a pre-configured logger with console output and optional
rotating file handler. All bot modules should import `get_logger`
and create module-level loggers.

Usage:
    from bot.utils.logger import get_logger
    logger = get_logger(__name__)
    logger.info("Bot started")
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


_LOG_FORMAT = "%(asctime)s │ %(levelname)-8s │ %(name)-25s │ %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_LOG_DIR = Path("logs")


def setup_logging(level: str = "INFO") -> None:
    """
    Configure root logger with console and file handlers.

    Args:
        level: Logging level string (DEBUG, INFO, WARNING, ERROR).
    """
    _LOG_DIR.mkdir(exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Prevent duplicate handlers on re-init
    root_logger.handlers.clear()

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # ── Console handler ──────────────────────────────────────────────────
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    root_logger.addHandler(console)

    # ── File handler (rotating, 5 MB max, 3 backups) ─────────────────────
    file_handler = RotatingFileHandler(
        _LOG_DIR / "bot.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Quiet noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a named logger.

    Args:
        name: Logger name, typically __name__.

    Returns:
        Configured Logger instance.
    """
    return logging.getLogger(name)
