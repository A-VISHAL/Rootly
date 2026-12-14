# Rootly — AI-Powered SRE & Incident Management Platform

**Rootly** is an open-source, locally runnable Site Reliability Engineering (SRE) and incident management platform. It combines deterministic observability with Retrieval-Augmented Generation (RAG) and a local LLM to detect application failures, investigate root causes, recommend fixes, execute human-approved recovery actions, and verify recovery.

> **Project Status:** Phase 3 (Monitoring & Observability) complete. Ready for Phase 4 (Incident Detection and Alerting).

---

## Prerequisites & Requirements

- **OS:** Linux (tested on Linux Mint) / macOS / WSL2
- **Python:** 3.11+ (with `venv`)
- **Containers:** Docker Engine & Docker Compose v2 (recommended: 8+ GB RAM or swap enabled when running the full observability stack)
- **Python Packages** (listed in [`requirements.txt`](./requirements.txt)):
  - `fastapi==0.115.6`
  - `uvicorn==0.34.0`
  - `prometheus-client==0.21.1`
  - `pytest==8.3.4`
  - `httpx==0.28.1`
- **Future Phases:** Ollama (local LLM) and ChromaDB (vector store) will be added in Phases 5–6.

---

## Quickstart (Local Development)

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the FastAPI application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 4. Run unit tests
pytest -v
```

### Available Endpoints (Phase 1)

- `GET /` — Service metadata (`service`, `version`, `environment`, `status`)
- `GET /health` — Health check probe
- `GET /metrics` — Prometheus exposition metrics (`http_requests_total`, `http_request_duration_seconds`)
- `GET /simulate-error?reason=...` — Deliberately returns HTTP 500 for testing
- `GET /simulate-slow?delay_ms=1000` — Simulates delayed responses (`0`–`10000` ms)

### Quickstart (Docker — Phase 2)

```bash
# 1. Build the Docker image
docker build -t rootly:phase2 .

# 2. Run the container
docker run -d --name rootly-app -p 8000:8000 --restart unless-stopped rootly:phase2

# 3. Check container status and logs
docker ps --filter name=rootly-app
docker logs -f rootly-app

# 4. Run unit tests inside the container
docker exec rootly-app pytest -v

# 5. Stop and remove the container
docker stop rootly-app && docker rm rootly-app
```

You can also use Docker Compose with `.env.example` copied to `.env`:

```bash
cp .env.example .env
docker compose up -d --build
docker compose down
```

### Monitoring & Observability Stack (Phase 3)

Rootly's observability stack runs in Docker Compose on `rootly-net`:
- **Rootly App (`rootly-app`):** Exposes `/health`, `/metrics`, and structured JSON logs to stdout.
- **Prometheus (`rootly-prometheus`):** Scrapes `rootly-app:8000/metrics` every `5s` with persistent TSDB storage (`prometheus_data`).
- **Grafana Alloy (`rootly-alloy`):** Reads `rootly-app` Docker logs via `/var/run/docker.sock`, parses JSON fields (`request_id`, `method`, `path`, `status_code`, `duration_ms`, `error_type`), and forwards them to Loki.
- **Grafana Loki (`rootly-loki`):** Stores indexed logs with `168h` retention (`loki_data`).
- **Grafana (`rootly-grafana`):** Auto-provisions Prometheus & Loki data sources and the **Rootly — Application Observability** dashboard (`grafana_data`).

#### Service URLs

- **Rootly App:** http://localhost:8000 (Swagger docs: http://localhost:8000/docs)
- **Prometheus UI:** http://localhost:9090
- **Loki API:** http://localhost:3100/ready
- **Grafana UI:** http://localhost:3000 (default credentials in `.env.example`: `admin` / `rootly-local-dev`)

#### Startup & Shutdown

```bash
# Start all services
docker compose up -d

# Check service status
docker compose ps

# Stop services (preserves volumes/data)
docker compose down
```

#### Querying Metrics (Prometheus / Grafana)

- Total requests: `sum(http_requests_total)`
- Request rate (req/s): `sum(rate(http_requests_total[1m]))`
- HTTP 5xx count: `sum(http_requests_total{status_code=~"5.."})`
- P95 latency (ms): `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[1m])) by (le)) * 1000`

#### Querying Logs (Loki / Grafana Explore)

- All Rootly logs: `{service="rootly-app"}`
- Error logs: `{service="rootly-app", level="ERROR"}`
- HTTP 500 logs: `{service="rootly-app"} | json | status_code="500"`
- Filter by request ID: `{service="rootly-app"} | json | request_id="<uuid>"`

---

## Core Capabilities

- **Deterministic Detection:** Prometheus scrapes application metrics and evaluates alert rules; Alertmanager deduplicates and routes alerts to Rootly.
- **Unified Observability:** Grafana dashboards visualize CPU, memory, request rate, error rate, latency, and Loki application logs.
- **RAG Troubleshooting:** ChromaDB indexes runbooks, troubleshooting guides, and past incident reports to retrieve relevant context with source citations.
- **Evidence-Grounded AI Investigation:** Ollama runs a local LLM that analyzes real metrics, logs, deployment history, and RAG sources—clearly separating confirmed facts from hypotheses.
- **Controlled Recovery:** Allowlisted recovery actions (e.g., restart, rollback) require human approval, maintain full audit logs, prevent retry loops, and verify recovery via `/health` and Prometheus metrics.
- **CI/CD Correlation:** GitHub Actions automates testing and builds while tracking deployments for incident correlation.

---

## Tech Stack

- **Backend:** Python, FastAPI
- **Containers:** Docker, Docker Compose
- **Observability:** Prometheus, Alertmanager, Loki, Grafana
- **AI & RAG:** Ollama (local LLM), ChromaDB
- **CI/CD:** Git, GitHub, GitHub Actions

---

## Documentation

- [Project Plan](./docs/PROJECT_PLAN.md) — Problem statement, stack, milestones, and acceptance criteria.
- [System Architecture](./docs/ARCHITECTURE.md) — Component responsibilities, data flow, and architectural rules.
- [Learning Roadmap](./docs/LEARNING_ROADMAP.md) — Skills and concepts covered in each phase.
- [Phase Tracker](./PHASES.md) — Checklist for tracking progress from Phase 0 to Phase 10.

