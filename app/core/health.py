"""
Enhanced health check.

Equivalent to NestJS: @nestjs/terminus HealthController
Returns environment, version, and uptime info.
"""

import time

from app.core.config import get_settings

_start_time = time.time()


def health() -> dict:
    """Return health status with environment metadata."""
    settings = get_settings()
    uptime_seconds = round(time.time() - _start_time, 2)

    return {
        "status": "ok",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "uptime_seconds": uptime_seconds,
    }
