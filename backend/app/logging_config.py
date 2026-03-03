"""
Logging configuration.
Sets up structured logging with file rotation and context filtering.
"""

import logging
import logging.handlers
import sys
import json
from datetime import datetime
from typing import Optional
from pathlib import Path

from app.config import get_settings


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id

        if hasattr(record, "wallet_id"):
            log_data["wallet_id"] = record.wallet_id

        if hasattr(record, "duration_ms"):
            log_data["duration_ms"] = record.duration_ms

        return json.dumps(log_data)


class ContextFilter(logging.Filter):
    """Filter to inject context variables into log records."""

    _context = {}

    @classmethod
    def set_context(cls, **kwargs):
        """Set context variables."""
        cls._context.update(kwargs)

    @classmethod
    def clear_context(cls):
        """Clear context variables."""
        cls._context.clear()

    def filter(self, record: logging.LogRecord) -> bool:
        """Inject context into log record."""
        for key, value in self._context.items():
            setattr(record, key, value)
        return True


def setup_logging(debug: bool = False) -> None:
    """Setup application logging with file rotation and structured format."""
    settings = get_settings()
    
    log_level = logging.DEBUG if debug or settings.DEBUG else logging.INFO

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addFilter(ContextFilter())

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(console_formatter)
    console_handler.addFilter(ContextFilter())
    root_logger.addHandler(console_handler)

    # Application log file
    file_handler = logging.handlers.RotatingFileHandler(
        log_dir / "app.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)
    file_formatter = JSONFormatter()
    file_handler.setFormatter(file_formatter)
    file_handler.addFilter(ContextFilter())
    root_logger.addHandler(file_handler)

    # Error log file
    error_handler = logging.handlers.RotatingFileHandler(
        log_dir / "app_errors.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    error_handler.addFilter(ContextFilter())
    root_logger.addHandler(error_handler)

    # Security audit log
    security_handler = logging.handlers.RotatingFileHandler(
        log_dir / "security_audit.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    security_handler.setLevel(logging.INFO)
    security_handler.setFormatter(file_formatter)
    security_handler.addFilter(ContextFilter())
    root_logger.addHandler(security_handler)

    # Configure specific loggers
    logging.getLogger("app").setLevel(log_level)
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    root_logger.info(
        f"{settings.APP_NAME} v{settings.APP_VERSION} logging configured",
        extra={
            "debug_mode": settings.DEBUG,
            "log_level": logging.getLevelName(log_level),
        },
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)


def log_with_context(
    logger: logging.Logger,
    level: int,
    message: str,
    request_id: Optional[str] = None,
    wallet_id: Optional[str] = None,
    **extra_fields,
) -> None:
    """Log message with context variables."""
    extra = {}
    if request_id:
        extra["request_id"] = request_id
    if wallet_id:
        extra["wallet_id"] = wallet_id
    extra.update(extra_fields)

    logger.log(level, message, extra=extra)
