"""Application endpoints: health, metrics, business routes, and failure simulation."""

import asyncio
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.core.config import settings

logger = logging.getLogger("rootly.api")

router = APIRouter()


@router.get("/")
async def root() -> dict[str, str]:
    """Basic service info endpoint."""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "running",
    }


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness and readiness probe endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/metrics")
async def metrics() -> Response:
    """Expose Prometheus metrics in exposition format."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@router.get("/simulate-error")
async def simulate_error(
    reason: str = Query(default="Simulated internal server failure", max_length=200),
) -> None:
    """Deliberately raise an HTTP 500 error for alerting and recovery testing."""
    logger.error(
        "Simulated failure triggered: %s",
        reason,
        extra={"error_type": "SimulatedFailure"},
    )
    raise HTTPException(status_code=500, detail=reason)


@router.get("/simulate-slow")
async def simulate_slow(
    delay_ms: int = Query(default=1000, ge=0, le=10000),
) -> dict[str, int | str]:
    """Simulate a slow response by sleeping asynchronously for `delay_ms`."""
    logger.warning("Simulating slow response with delay_ms=%d", delay_ms)
    await asyncio.sleep(delay_ms / 1000.0)
    return {
        "status": "completed",
        "delay_ms": delay_ms,
    }

