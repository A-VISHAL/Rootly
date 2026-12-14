"""Unit tests for Rootly Phase 1 FastAPI endpoints, metrics, and logging."""

import json
import logging

from fastapi.testclient import TestClient

from app.core.logging import JsonFormatter
from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"
    assert "service" in data
    assert "version" in data
    assert "X-Request-ID" in response.headers


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_simulate_error_returns_500():
    response = client.get("/simulate-error?reason=Database+connection+lost")
    assert response.status_code == 500
    assert response.json()["detail"] == "Database connection lost"


def test_simulate_slow_endpoint():
    response = client.get("/simulate-slow?delay_ms=50")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["delay_ms"] == 50


def test_simulate_slow_validation_rejects_negative_delay():
    response = client.get("/simulate-slow?delay_ms=-10")
    assert response.status_code == 422


def test_metrics_endpoint_exposes_counters_and_histograms():
    # Generate at least one 200 and one 500 before scraping /metrics
    client.get("/health")
    client.get("/simulate-error")

    response = client.get("/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]

    body = response.text
    assert "http_requests_total" in body
    assert 'endpoint="/health"' in body
    assert 'status_code="500"' in body
    assert "http_request_duration_seconds_bucket" in body


def test_structured_json_log_formatter():
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="rootly.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Test log message",
        args=(),
        exc_info=None,
    )
    record.request_id = "req-123"
    record.status_code = 200

    parsed = json.loads(formatter.format(record))
    assert parsed["level"] == "INFO"
    assert parsed["logger"] == "rootly.test"
    assert parsed["message"] == "Test log message"
    assert parsed["request_id"] == "req-123"
    assert parsed["status_code"] == 200
    assert "timestamp" in parsed

