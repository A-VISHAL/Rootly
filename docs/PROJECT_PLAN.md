# Rootly — Project Plan

## 1. Problem Statement

Modern web applications fail in subtle and noisy ways: memory leaks, sudden traffic spikes, bad deployments, misconfigurations, or downstream dependency errors. In traditional setups, an engineer gets paged, manually checks dashboards for metrics, greps through logs, searches wikis or past postmortems for clues, runs a recovery command, and watches graphs to confirm things are healthy again. That manual loop is slow, stressful, and error-prone.

**Rootly** is an AI-powered Site Reliability Engineering (SRE) and incident management platform designed to automate and structure this loop safely:
1. **Detect** application failures deterministically using metrics and alerting rules.
2. **Collect** context (metrics, logs, and recent deployment history).
3. **Retrieve** relevant runbooks and past incident reports using Retrieval-Augmented Generation (RAG).
4. **Investigate** root causes using a locally hosted LLM, strictly separating confirmed facts from hypotheses.
5. **Recover** through controlled, logged, and human-approved actions.
6. **Verify** recovery using deterministic health checks and Prometheus metrics before closing an incident.

Rootly is not a toy chatbot or a static dashboard—every stage relies on real observability, vector search, local inference, and verifiable recovery automation.

---

## 2. Technology Stack & Rationale

All chosen technologies are free, open-source, and runnable locally on **Linux Mint** via Docker Compose:

| Layer | Technology | Why It Is Used |
| :--- | :--- | :--- |
| **Backend & API** | Python 3.11+ & FastAPI | Fast, clean, async-ready web framework with automatic OpenAPI docs and strong typing. |
| **Containerization** | Docker & Docker Compose | Reproducible local multi-service orchestration without needing Kubernetes in the MVP. |
| **Metrics & Alerting** | Prometheus (+ Alertmanager) | Industry-standard time-series metrics scraping and deterministic alert rule evaluation. |
| **Log Aggregation** | Loki (+ Promtail / Docker driver) | Lightweight, Prometheus-like log aggregation that pairs naturally with Grafana. |
| **Visualization** | Grafana | Unified dashboards for metrics (Prometheus) and logs (Loki). |
| **Vector Database** | ChromaDB | Simple, local-first vector store for indexing and querying runbooks and postmortems. |
| **Local LLM** | Ollama | Runs open-weight LLMs (e.g., Llama 3 / Mistral / Qwen) locally with zero API cost or data leakage. |
| **CI/CD & Versioning** | Git, GitHub, GitHub Actions | Version control, automated testing, linting, container builds, and deployment correlation. |

> **Note on Kubernetes:** Kubernetes is intentionally excluded from the initial MVP to keep local development fast and focused on core SRE principles. It can be introduced in a future phase once the Docker Compose stack is solid.

---

## 3. Proposed System Architecture (Summary)

Rootly separates responsibilities cleanly so no single component tries to do everything:

- **Monitored Application & Incident Receiver (FastAPI):** Serves business endpoints, exposes `/health` and `/metrics`, emits structured logs, provides controlled failure simulation endpoints for testing, and hosts Rootly's incident receiver, investigation orchestrator, and recovery engine.
- **Prometheus & Alertmanager:** Scrapes `/metrics`, evaluates alert rules (downtime, high error rate, high latency, resource spikes), and fires deduplicated webhooks to Rootly.
- **Loki:** Collects structured application logs so Rootly and engineers can inspect what happened around an alert timestamp.
- **Grafana:** Visualizes CPU, memory, request rate, error rate, latency, and logs.
- **ChromaDB (RAG):** Stores chunked, embedded runbooks, troubleshooting guides, and past incident reports; retrieves relevant context with source citations.
- **Ollama (LLM):** Receives structured incident evidence (alert payload, metrics snapshot, log snippets, and RAG sources) and generates root-cause hypotheses and recommended fixes.
- **Recovery Engine:** Executes allowlisted, reversible recovery actions (e.g., service restart, rollback) only after human approval (for disruptive actions), logs every step, and verifies recovery deterministically.

*(See [ARCHITECTURE.md](./ARCHITECTURE.md) for component communication diagrams and strict boundary rules.)*

---

## 4. Planned Repository Folder Structure

The folder structure is modular without overengineering the MVP:

```text
Rootly/
├── README.md                   # Project overview and quickstart
├── PHASES.md                   # Phase-by-phase progress checklist
├── docs/                       # Planning, architecture, and learning docs
│   ├── PROJECT_PLAN.md
│   ├── ARCHITECTURE.md
│   └── LEARNING_ROADMAP.md
├── app/                        # FastAPI application, incident receiver, RAG, AI & recovery
│   ├── main.py                 # FastAPI entrypoint
│   ├── core/                   # Config, logging, security helpers
│   ├── api/                    # Route handlers (app, health, metrics, incidents, recovery)
│   ├── incidents/              # Incident models, storage, deduplication
│   ├── rag/                    # Document loader, chunker, embeddings, ChromaDB client
│   ├── ai/                     # Ollama client, prompt builder, evidence guardrails
│   └── recovery/               # Action framework, approval workflow, verification
├── monitoring/                 # Observability configurations
│   ├── prometheus/             # prometheus.yml, alert_rules.yml
│   ├── alertmanager/           # alertmanager.yml
│   ├── loki/                   # loki-config.yml, promtail-config.yml
│   └── grafana/                # Datasources and dashboard JSONs
├── knowledge_base/             # Markdown runbooks, guides, and past incident reports
├── dashboard/                  # Rootly Incident & Investigation UI (Phase 9)
├── tests/                      # Unit, integration, and end-to-end tests
├── .github/workflows/          # GitHub Actions CI/CD pipelines (Phase 8)
├── Dockerfile                  # Application container definition
├── docker-compose.yml          # Multi-service local orchestration
└── requirements.txt            # Python dependencies
```

*(Folders like `app/`, `monitoring/`, `knowledge_base/`, `dashboard/`, and `tests/` will be created incrementally as we enter their respective phases.)*

---

## 5. Development Phases, Milestones & Acceptance Criteria

### Phase 0 — Project Planning and Architecture (Current Phase)
- **Deliverables:** `README.md`, `PHASES.md`, `docs/PROJECT_PLAN.md`, `docs/ARCHITECTURE.md`, `docs/LEARNING_ROADMAP.md`.
- **Acceptance Criteria:** All planning documents are consistent, cover all 10 phases, and establish clear architectural boundaries.

### Phase 1 — Application Development
- **Milestone:** Working FastAPI service with observability hooks and failure simulation.
- **Tasks:** Build FastAPI app; implement core endpoints, `/health`, and Prometheus `/metrics`; add structured JSON logging; add controlled failure simulation endpoints (e.g., 500 errors, latency, memory/CPU stress); write unit tests.
- **Acceptance Criteria:** `pytest` passes; `/health` returns 200 OK; `/metrics` outputs valid Prometheus exposition format; failure endpoints reliably trigger simulated errors.

### Phase 2 — Dockerization
- **Milestone:** Containerized FastAPI service running via Docker Compose.
- **Tasks:** Create `Dockerfile` and `docker-compose.yml`; externalize config via `.env`; configure container healthchecks.
- **Acceptance Criteria:** `docker compose up --build` starts the app cleanly and Docker reports container status as `healthy`.

### Phase 3 — Monitoring and Observability
- **Milestone:** Full metrics and log visibility in Grafana.
- **Tasks:** Add Prometheus, Loki (with log shipping), and Grafana to Docker Compose; configure scrape targets; build Grafana dashboards for CPU, memory, request count, error rate, and response latency; link logs and metrics.
- **Acceptance Criteria:** Prometheus shows target `UP`; Grafana displays live metrics and searchable application logs.

### Phase 4 — Incident Detection and Alerting
- **Milestone:** Automated alert detection and deduplicated incident storage.
- **Tasks:** Write Prometheus alert rules (high error rate, downtime, high latency/resource usage); configure Alertmanager webhook delivery; build FastAPI `/incidents/webhook` receiver; store incidents with metadata; deduplicate ongoing alerts using alert fingerprints.
- **Acceptance Criteria:** Triggering the failure endpoint fires a Prometheus alert, Alertmanager delivers it once, and Rootly stores an active incident without creating duplicates.

### Phase 5 — RAG Knowledge System
- **Milestone:** Local semantic search over SRE runbooks and past incidents.
- **Tasks:** Add ChromaDB; build ingestion pipeline (chunking + embeddings) for `knowledge_base/`; implement semantic query API returning top chunks with source file/section citations; evaluate retrieval quality with sample queries.
- **Acceptance Criteria:** Querying a failure symptom (e.g., "HTTP 500 spike after deploy") returns the matching runbook with accurate source references.

### Phase 6 — AI Incident Investigation
- **Milestone:** Evidence-grounded root-cause analysis using Ollama.
- **Tasks:** Run Ollama locally with a suitable model; gather incident alert, metrics snapshot, recent Loki logs, and RAG results; build structured prompts that separate **Confirmed Facts** from **Hypotheses**; forbid inventing unseen metrics/logs.
- **Acceptance Criteria:** Given a simulated incident, Rootly generates a structured investigation report citing only real observed evidence and retrieved runbooks.

### Phase 7 — Controlled Automated Recovery
- **Milestone:** Safe, human-approved recovery and deterministic verification.
- **Tasks:** Build allowlisted recovery action framework (e.g., container/service restart, config/version rollback); require explicit human approval for disruptive actions; log all actions and outcomes; verify recovery via `/health` and Prometheus error-rate/uptime checks; add cooldowns/max-retry guards to prevent recovery loops.
- **Acceptance Criteria:** An approved recovery action resolves a simulated failure, logs the audit trail, and marks the incident resolved only after health and metrics confirm recovery.

### Phase 8 — GitHub Integration and CI/CD
- **Milestone:** Automated quality checks, build pipeline, and deployment correlation.
- **Tasks:** Initialize Git & push to GitHub; add GitHub Actions for linting, unit tests, and Docker builds; track deployment versions/timestamps; correlate incidents with recent deployments; support approved rollback workflows.
- **Acceptance Criteria:** Pushing code triggers GitHub Actions CI; Rootly records deployment metadata and flags recent deploys during incident investigation.

### Phase 9 — Rootly Dashboard
- **Milestone:** Clean web UI for operators to inspect and act on incidents.
- **Tasks:** Build an incident dashboard showing status, severity, timeline, AI investigation reports, RAG sources, recommended actions, approval buttons, execution logs, and verification status.
- **Acceptance Criteria:** An operator can view an active incident, review AI + RAG findings, approve a recovery action, and see verified resolution from the browser.

### Phase 10 — Testing, Security, and Deployment
- **Milestone:** Production-ready, tested, secured, and documented platform.
- **Tasks:** Run end-to-end failure-to-recovery tests across multiple scenarios; secure API endpoints and secrets; add audit logs and basic access controls; finalize operational docs and prepare a live demo.
- **Acceptance Criteria:** End-to-end test suite passes; sensitive endpoints require authentication; full demo runs reproducibly from a fresh `docker compose up`.

---

## 6. Prerequisites & Local Environment (Linux Mint)

Before starting Phase 1, ensure the following are available on your Linux Mint machine:
- **Python 3.11+** (`python3 --version`, `python3 -m venv`)
- **Docker Engine & Docker Compose v2** (`docker --version`, `docker compose version`)
- **Git** (`git --version`)
- **Ollama** (can run natively on Linux Mint or in Docker; GPU optional, CPU works with smaller quantized models like `llama3.2:3b` or `qwen2.5:3b`)
- **8–16 GB RAM recommended** to run FastAPI, Prometheus, Grafana, Loki, ChromaDB, and a small local LLM comfortably.

