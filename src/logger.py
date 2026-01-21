"""COMP Logging - Centralized logging for progress tracking and debugging."""
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# Log format constants
LOG_FMT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_FMT_DEBUG = "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s"
DATE_FMT = "%Y-%m-%d %H:%M:%S"


def setup_logger(
    name: str = "comp",
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    debug: bool = False
) -> logging.Logger:
    """
    Configure and return a logger instance.

    Args:
        name: Logger name (default: comp)
        level: Logging level (default: INFO)
        log_file: Optional file path for persistent logs
        debug: Enable debug mode with verbose output

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG if debug else level)

    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()

    # Console handler - always present
    console = logging.StreamHandler(sys.stderr)
    console.setLevel(logging.DEBUG if debug else level)
    console.setFormatter(logging.Formatter(
        LOG_FMT_DEBUG if debug else LOG_FMT,
        datefmt=DATE_FMT
    ))
    logger.addHandler(console)

    # File handler - if log_file specified
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # Always capture everything to file
        file_handler.setFormatter(logging.Formatter(LOG_FMT_DEBUG, datefmt=DATE_FMT))
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "comp") -> logging.Logger:
    """Get existing logger or create default one."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger


# Default log file location
DEFAULT_LOG_DIR = Path(__file__).parent.parent / "logs"
DEFAULT_LOG_FILE = DEFAULT_LOG_DIR / f"comp_{datetime.now().strftime('%Y%m%d')}.log"


class LogContext:
    """Context manager for operation logging with timing."""

    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.info(f"START: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = (datetime.now() - self.start_time).total_seconds()
        if exc_type:
            self.logger.error(f"FAIL: {self.operation} ({elapsed:.2f}s) - {exc_val}")
        else:
            self.logger.info(f"DONE: {self.operation} ({elapsed:.2f}s)")
        return False  # Don't suppress exceptions
