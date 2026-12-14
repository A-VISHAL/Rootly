"""FastAPI application entrypoint with request metrics, logging, and error handling."""

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.metrics import HTTP_REQUEST_DURATION_SECONDS, HTTP_REQUESTS_TOTAL

configure_logging(settings.log_level)
logger = logging.getLogger("rootly.app")

app = FastAPI(
    title="Rootly Monitored Sample App",
    version=settings.app_version,
    description="Sample FastAPI service instrumented with Prometheus metrics and structured logging.",
)
app.include_router(router)


def _resolve_endpoint(request: Request) -> str:
    """Return the matched route template to prevent high-cardinality metric labels."""
    route = request.scope.get("route")
    if route is not None and hasattr(route, "path"):
        return str(route.path)
    return request.url.path


@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    """Record request metrics, response latency, and structured access logs."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start_time = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        logger.exception(
            "Unhandled exception while processing request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
            },
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "request_id": request_id,
            },
            headers={"X-Request-ID": request_id},
        )
    finally:
        duration_seconds = time.perf_counter() - start_time
        endpoint = _resolve_endpoint(request)

        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=str(status_code),
        ).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration_seconds)

        logger.info(
            "HTTP request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": endpoint,
                "status_code": status_code,
                "duration_ms": round(duration_seconds * 1000, 2),
            },
        )

