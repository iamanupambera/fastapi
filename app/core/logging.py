"""
Logging configuration using loguru.

Equivalent to NestJS: winston.config.ts
- Development: colorized console output
- Production: JSON format + file rotation (error.log, combined.log)
"""

import sys
from pathlib import Path

from loguru import logger

from app.core.config import get_settings


def setup_logging() -> None:
    """Configure loguru based on environment — mirrors winston transports in NestJS."""
    settings = get_settings()

    # Remove default handler
    logger.remove()

    if settings.is_production:
        # Console: JSON format (like winston JSON transport in prod)
        logger.add(
            sys.stdout,
            level="INFO",
            format="{message}",
            serialize=True,  # JSON output
        )

        # File: error.log (like winston error file transport)
        log_dir = Path(settings.LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)

        logger.add(
            str(log_dir / "error.log"),
            level="ERROR",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
            rotation="10 MB",
            retention="30 days",
            serialize=True,
        )

        # File: combined.log (like winston combined file transport)
        logger.add(
            str(log_dir / "combined.log"),
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
            rotation="10 MB",
            retention="30 days",
            serialize=True,
        )
    else:
        # Development: colorized console (like winston colorize in dev)
        logger.add(
            sys.stdout,
            level=settings.LOG_LEVEL,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "<level>{message}</level>"
            ),
            colorize=True,
        )
