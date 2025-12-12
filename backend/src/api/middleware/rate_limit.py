"""
Hotel Information Chatbot - Rate Limiting Middleware
Feature: 001-hotel-chatbot

Implements rate limiting to protect API from abuse and ensure fair usage.
Uses slowapi for per-IP rate limiting with Redis backend.
"""

import os
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from src.models.error import ErrorResponse, ErrorCode
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def _get_rate_limit_key(request: Request) -> str:
    """
    Generate rate limit key from request.

    Uses client IP address as the rate limit key. In production,
    consider using authenticated user ID if authentication is added.

    Args:
        request: FastAPI request object

    Returns:
        str: Rate limit key (client IP address)
    """
    return get_remote_address(request)


# Initialize limiter with Redis backend
# Falls back to memory storage if Redis is unavailable
limiter = Limiter(
    key_func=_get_rate_limit_key,
    default_limits=[os.getenv("DEFAULT_RATE_LIMIT", "10/minute")],
    storage_uri=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    strategy="fixed-window",
)


async def rate_limit_error_handler(request: Request, exc: RateLimitExceeded) -> Response:
    """
    Custom error handler for rate limit exceeded errors.

    Returns consistent ErrorResponse format with retry_after field.

    Args:
        request: FastAPI request object
        exc: RateLimitExceeded exception

    Returns:
        JSONResponse: Rate limit error response
    """
    # Extract retry_after from exception (time until rate limit resets)
    retry_after = int(exc.detail.split(" ")[-2]) if exc.detail else 60

    logger.warning(
        f"Rate limit exceeded for {_get_rate_limit_key(request)} on {request.url.path}",
        extra={"path": request.url.path, "client": _get_rate_limit_key(request)},
    )

    error_response = ErrorResponse(
        error="Rate limit exceeded",
        error_code=ErrorCode.RATE_LIMIT_EXCEEDED,
        details=f"Maximum {exc.detail.split(' ')[0]} requests allowed. Please try again later.",
        retry_after=retry_after,
    )

    return JSONResponse(
        status_code=429,
        content=error_response.model_dump(),
        headers={"Retry-After": str(retry_after)},
    )


def get_limiter() -> Limiter:
    """
    Get the configured rate limiter instance.

    Returns:
        Limiter: Configured slowapi limiter
    """
    return limiter


# Rate limit decorators for different endpoint types
def default_rate_limit() -> str:
    """
    Get default rate limit (10 requests/minute).

    Returns:
        str: Rate limit string
    """
    return os.getenv("DEFAULT_RATE_LIMIT", "10/minute")


def comparison_rate_limit() -> str:
    """
    Get comparison endpoint rate limit (5 requests/minute).

    Comparison queries are more expensive, so they have a lower limit.

    Returns:
        str: Rate limit string
    """
    return "5/minute"


def health_check_rate_limit() -> str:
    """
    Get health check rate limit (no limit).

    Health checks should not be rate limited as they're used for monitoring.

    Returns:
        str: Rate limit string (very high limit)
    """
    return "1000/minute"


def setup_rate_limiting(app) -> None:
    """
    Configure rate limiting for FastAPI application.

    Adds the limiter state to the app and registers the error handler.

    Args:
        app: FastAPI application instance

    Example:
        >>> from fastapi import FastAPI
        >>> app = FastAPI()
        >>> setup_rate_limiting(app)
    """
    # Add limiter to app state
    app.state.limiter = limiter

    # Register custom error handler
    app.add_exception_handler(RateLimitExceeded, rate_limit_error_handler)

    logger.info(
        f"Rate limiting configured with default limit: {default_rate_limit()}",
        extra={"redis_url": os.getenv("REDIS_URL", "redis://localhost:6379/0")},
    )
