# Rootly — System Architecture

## 1. Architectural Principles

Rootly is built around strict separation of concerns so that deterministic reliability tools and probabilistic AI tools each do what they are best at:

1. **Prometheus** owns metrics collection and alert rule evaluation.
2. **Loki** owns application log collection and querying.
3. **GitHub Actions** owns CI/CD automation and deployment tracking.
4. **RAG (ChromaDB)** retrieves relevant troubleshooting knowledge; it never detects failures.
5. **The LLM (Ollama)** analyzes collected evidence and suggests root causes and fixes; it never invents metrics or logs.
6. **Recovery actions** must be allowlisted, human-approved (when disruptive), logged, and protected against retry loops.
7. **The AI never declares an incident resolved**—only deterministic health checks and Prometheus metrics can verify recovery.
8. **Core monitoring and alerting** must continue working even if Ollama or ChromaDB is offline.

---

## 2. High-Level Component Diagram

```text
                  +-----------------------+
                  |   GitHub & Actions    |
                  | (CI/CD & Deploy Info) |
                  +-----------+-----------+
                              | deployment metadata
                              v
+---------------+    /metrics   +--------------------+    alerts     +------------------+
|  FastAPI App  | <------------ |     Prometheus     | ------------> |   Alertmanager   |
| (Target +     |               | (Scrape & Rules)   |               | (Deduplicate &   |
|  Failure Sim) |               +---------+----------+               |  Route Webhook)  |
+-------+-------+                         |                          +--------+---------+
        |                                 | metrics query                     |
        | JSON logs                       v                                   | webhook
        +-------> +--------+    +--------------------+                        |
                  |  Loki  |    |      Grafana       |                        |
                  +---+----+    | (Metrics + Logs UI)|                        |
                      |         +--------------------+                        |
                      | log query                                             v
                      |         +---------------------------------------------+--------+
                      +-------> |              Rootly Core (FastAPI)                   |
                                |  - Incident Receiver & Deduplicator                  |
                                |  - Investigation Orchestrator                        |
                                |  - Recovery Engine (Approval + Verification)         |
                                +------+----------------------------+------------------+
                                       |                            |
                          query context|                            | prompt + evidence
                                       v                            v
                                +--------------+            +---------------+
                                |   ChromaDB   |            |    Ollama     |
                                | (RAG Store)  |            |  (Local LLM)  |
                                +--------------+            +---------------+
```

---

## 3. Component Responsibilities

### 3.1 Monitored Application (FastAPI)
- Serves business/demo endpoints and controlled failure-simulation endpoints (e.g., `/simulate/error`, `/simulate/latency`).
- Exposes `/health` for liveness/readiness checks.
- Exposes `/metrics` in Prometheus exposition format (request count, error count, latency histograms, process stats).
- Emits structured JSON logs (timestamp, level, request ID, endpoint, status code, error trace).

### 3.2 Prometheus & Alertmanager
- **Prometheus** scrapes `/metrics` on a fixed interval (e.g., every 15s) and evaluates deterministic alert rules (e.g., `HighErrorRate`, `ServiceDown`, `HighLatency`).
- **Alertmanager** groups, deduplicates, and sends alert webhooks to Rootly's incident receiver.

### 3.3 Loki & Log Shipping
- Collects container/application logs and indexes labels (`service`, `environment`, `level`).
- Provides an HTTP query API so Rootly can fetch logs from the exact time window of an incident.

### 3.4 Grafana
- Connects to Prometheus and Loki as data sources.
- Displays operational dashboards: CPU, memory, request rate, HTTP 5xx error rate, response latency (p50/p95/p99), and live log streams.

### 3.5 Rootly Incident Receiver & Store
- Receives Alertmanager webhooks via `POST /incidents/webhook`.
- Uses alert fingerprints and incident status (`open`, `investigating`, `recovering`, `resolved`) to avoid duplicate incidents for the same ongoing failure.
- Stores incident metadata, timeline events, investigation reports, and recovery audit logs.

### 3.6 RAG Knowledge System (ChromaDB)
- Ingests markdown runbooks, troubleshooting guides, and past incident postmortems from `knowledge_base/`.
- Splits documents into chunks, generates embeddings, and stores them in ChromaDB.
- Returns top-k relevant chunks along with source filenames and section titles.

### 3.7 AI Investigation Engine (Ollama)
- Builds a structured investigation prompt containing:
  - Alert details (name, severity, start time)
  - Recent Prometheus metric values
  - Recent Loki error logs
  - Recent deployment info (from GitHub/CI tracking)
  - Retrieved RAG runbook snippets
- Instructs the local LLM to output:
  - **Confirmed Facts** (directly observed in metrics/logs)
  - **Possible Root Causes (Hypotheses)**
  - **Supporting Evidence & Citations**
  - **Recommended Recovery Actions**

### 3.8 Controlled Recovery Engine
- Maps incident types or recommendations to a strict allowlist of actions (e.g., `restart_service`, `rollback_deployment`, `clear_cache`).
- Enforces **human-in-the-loop approval** before executing disruptive actions.
- Enforces **cooldowns and max-attempt limits** to prevent infinite restart/rollback loops.
- After execution, runs **deterministic verification** (`/health` + Prometheus error rate check) before marking the incident `resolved`.

### 3.9 Rootly Dashboard (Phase 9)
- Web UI for operators to view active/past incidents, inspect AI reports and RAG sources, approve or reject recovery actions, and monitor verification status.

---

## 4. End-to-End Communication Flow

1. **Failure occurs** (or is triggered via a controlled failure endpoint).
2. **Prometheus** scrapes `/metrics`, detects threshold breach, and fires an alert to **Alertmanager**.
3. **Alertmanager** sends a webhook to **Rootly** (`POST /incidents/webhook`).
4. **Rootly** deduplicates the alert, creates/updates an incident record, and triggers an investigation.
5. **Rootly** queries **Prometheus** (metrics snapshot), **Loki** (recent error logs), and **ChromaDB** (relevant runbooks).
6. **Rootly** sends the collected evidence to **Ollama** and stores the resulting investigation report.
7. **Operator** reviews the report and recommended action in the **Rootly Dashboard** and clicks **Approve**.
8. **Recovery Engine** executes the approved action, logs the result, and polls `/health` + **Prometheus** to verify recovery.
9. Once metrics return to normal, **Rootly** marks the incident `resolved` and updates the timeline.

