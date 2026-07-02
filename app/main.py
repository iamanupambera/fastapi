"""
FastAPI application entry point.

Equivalent to NestJS: main.ts + app.module.ts
Sets up middleware, exception handlers, routers, and Swagger docs.
"""

import signal
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from loguru import logger

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.core.middleware import (
    RequestIDMiddleware,
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware,
)
from app.core.rate_limit import RateLimitMiddleware
from app.routers import health, task, user


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan — runs on startup and shutdown.

    Equivalent to NestJS: app.enableShutdownHooks()
    Handles graceful shutdown on SIGTERM/SIGINT.
    """
    settings = get_settings()
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} [{settings.APP_ENV}]")
    logger.info(f"Docs available at: http://{settings.HOST}:{settings.PORT}/docs")

    def handle_shutdown(signum, frame):
        logger.warning(f"Received signal {signum}, initiating graceful shutdown...")
        sys.exit(0)

    try:
        signal.signal(signal.SIGTERM, handle_shutdown)
    except ValueError:
        logger.warning(
            "Could not register SIGTERM signal handler. This is expected if running in a non-main thread (e.g. testing)."
        )

    yield

    # Cleanup resources here (DB connections, Redis, etc.)
    logger.info("Shutting down gracefully... cleaning up resources.")


def create_app() -> FastAPI:
    """Application factory — mirrors NestJS bootstrap() in main.ts."""
    settings = get_settings()

    # Setup logging (equivalent to WinstonModule.createLogger)
    setup_logging()

    # Create FastAPI app with metadata
    app = FastAPI(
        title=settings.APP_NAME,
        description="A User CRUD API built with FastAPI",
        version=settings.APP_VERSION,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # === Middleware Stack (order matters: last added = first executed) ===

    # CORS middleware (equivalent to app.enableCors() in NestJS)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
    )

    # GZip compression (equivalent to Express compression middleware)
    app.add_middleware(GZipMiddleware, minimum_size=500)

    # Trusted host middleware (part of helmet protection)
    if "*" not in settings.trusted_host_list:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.trusted_host_list,
        )

    # Security headers middleware (equivalent to helmet in NestJS)
    app.add_middleware(SecurityHeadersMiddleware)

    # Request ID middleware (adds X-Request-ID for tracing)
    app.add_middleware(RequestIDMiddleware)

    # Request logging middleware (equivalent to morgan in Express)
    app.add_middleware(RequestLoggingMiddleware)

    # Rate limiting (equivalent to NestJS RateLimitGuard)
    app.add_middleware(
        RateLimitMiddleware,
        max_requests=settings.RATE_LIMIT_MAX_REQUESTS,
        window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
    )

    # Global exception handlers (equivalent to NestJS exception filters)
    register_exception_handlers(app)

    # Register routers under /api/v1 prefix (equivalent to NestJS RouterModule.register)
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(user.router, prefix="/api/v1")
    app.include_router(task.router, prefix="/api/v1")

    @app.get("/", tags=["Root"])
    def root():
        return {"message": f"Welcome to {settings.APP_NAME}"}

    return app


app = create_app()
