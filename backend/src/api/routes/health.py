"""
Hotel Information Chatbot - Health Check Endpoint
Feature: 001-hotel-chatbot

Provides health check endpoint for monitoring and load balancer health checks.
"""

from fastapi import APIRouter, status
from pydantic import BaseModel, Field
from typing import Dict

from src.repositories.redis_client import get_redis_client
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Create router for health endpoints
router = APIRouter(prefix="/api", tags=["health"])


class HealthStatus(BaseModel):
    """
    Health check response model.

    Provides status of the API and its dependencies.
    """

    status: str = Field(
        ...,
        description="Overall health status (healthy, degraded, unhealthy)",
    )

    version: str = Field(
        ...,
        description="API version",
    )

    checks: Dict[str, bool] = Field(
        ...,
        description="Health status of individual dependencies",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "checks": {
                    "redis": True,
                },
            }
        }


@router.get(
    "/health",
    response_model=HealthStatus,
    status_code=status.HTTP_200_OK,
    summary="Health check endpoint",
    description="Returns health status of the API and its dependencies. "
    "Used by monitoring systems and load balancers.",
)
async def health_check() -> HealthStatus:
    """
    Health check endpoint.

    Checks connectivity to Redis and returns overall health status.

    Returns:
        HealthStatus: Health status response

    Status determination:
        - healthy: All checks pass
        - degraded: Some checks fail but API is operational
        - unhealthy: Critical checks fail
    """
    checks = {}

    # Check Redis connectivity
    try:
        redis_client = await get_redis_client()
        redis_healthy = await redis_client.health_check()
        checks["redis"] = redis_healthy
        logger.debug(f"Redis health check: {'passed' if redis_healthy else 'failed'}")
    except Exception as e:
        checks["redis"] = False
        logger.error(f"Redis health check failed: {e}", exc_info=True)

    # Determine overall status
    if all(checks.values()):
        overall_status = "healthy"
    elif any(checks.values()):
        overall_status = "degraded"
    else:
        overall_status = "unhealthy"

    logger.info(
        f"Health check completed: {overall_status}",
        extra={"checks": checks},
    )

    return HealthStatus(
        status=overall_status,
        version="1.0.0",
        checks=checks,
    )


@router.get(
    "/health/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness check endpoint",
    description="Returns 200 if the API is ready to accept requests. "
    "Used by Kubernetes readiness probes.",
)
async def readiness_check() -> Dict[str, str]:
    """
    Readiness check endpoint.

    Returns 200 if the API is ready to accept requests.
    This is a lightweight check used by Kubernetes readiness probes.

    Returns:
        dict: Readiness status
    """
    # Check if Redis is available
    try:
        redis_client = await get_redis_client()
        redis_healthy = await redis_client.health_check()

        if not redis_healthy:
            logger.warning("Readiness check failed: Redis not healthy")
            return {"status": "not ready", "reason": "Redis unavailable"}

    except Exception as e:
        logger.error(f"Readiness check failed: {e}", exc_info=True)
        return {"status": "not ready", "reason": str(e)}

    return {"status": "ready"}


@router.get(
    "/health/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness check endpoint",
    description="Returns 200 if the API is running. "
    "Used by Kubernetes liveness probes.",
)
async def liveness_check() -> Dict[str, str]:
    """
    Liveness check endpoint.

    Returns 200 if the API process is running.
    This is a lightweight check used by Kubernetes liveness probes.

    Returns:
        dict: Liveness status
    """
    return {"status": "alive"}
