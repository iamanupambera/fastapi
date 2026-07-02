"""
Middleware collection for the FastAPI application.

Includes:
- SecurityHeadersMiddleware (equivalent to helmet)
- RequestIDMiddleware (adds unique X-Request-ID to every request)
- RequestLoggingMiddleware (logs method, path, status, duration)
"""

import time
import uuid

from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to every response — equivalent to helmet in NestJS."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), payment=()"
        )
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Add a unique X-Request-ID header to every request/response.

    Useful for tracing requests across services and in logs.
    If the client sends X-Request-ID, it's preserved; otherwise a new UUID is generated.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        # Store in request state for access in route handlers
        request.state.request_id = request_id

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Log every HTTP request with method, path, status code, and duration.

    Equivalent to morgan/winston request logging in Express/NestJS.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        request_id = getattr(request.state, "request_id", "-")

        logger.info(
            "{method} {path} {status} {duration}ms [rid:{request_id}]",
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            duration=duration_ms,
            request_id=request_id,
        )

        return response
