# Rootly — Phase Tracker

Track progress across all 11 phases (Phase 0 through Phase 10). Do not skip phases or mark a phase complete until its acceptance criteria are verified.

---

## Phase 0 — Project Planning and Architecture
- [x] Inspect existing `dev` directory
- [x] Create `Rootly` project and `docs` directories
- [x] Write `docs/PROJECT_PLAN.md`
- [x] Write `docs/ARCHITECTURE.md`
- [x] Write `docs/LEARNING_ROADMAP.md`
- [x] Write `README.md` and `PHASES.md`

## Phase 1 — Application Development
- [x] Create Python virtual environment and project dependencies
- [x] Build FastAPI application structure
- [x] Implement core application endpoints
- [x] Add `/health` endpoint
- [x] Add Prometheus-compatible `/metrics` endpoint
- [x] Implement structured JSON logging
- [x] Add controlled failure simulation endpoints
- [x] Add and pass unit tests (`pytest`)

## Phase 2 — Dockerization
- [x] Create `Dockerfile` for the FastAPI application
- [x] Create `docker-compose.yml`
- [x] Configure environment variables (`.env.example`)
- [x] Verify container startup and Docker healthcheck

## Phase 3 — Monitoring and Observability
- [x] Add Prometheus to `docker-compose.yml` and configure scraping
- [x] Add Loki and log shipping for application logs
- [x] Add Grafana to `docker-compose.yml`
- [x] Build Grafana dashboards (CPU, memory, response time, error rate, request count)
- [x] Connect logs and metrics in Grafana

## Phase 4 — Incident Detection and Alerting
- [ ] Configure Prometheus alert rules (error rate, downtime, resource usage)
- [ ] Configure Alertmanager webhook delivery
- [ ] Build FastAPI incident receiver endpoint
- [ ] Store incoming incidents and metadata
- [ ] Implement alert deduplication for ongoing incidents

## Phase 5 — RAG Knowledge System
- [ ] Add ChromaDB to the stack
- [ ] Create `knowledge_base/` with runbooks, guides, and sample incident reports
- [ ] Build document chunking, embedding, and ingestion pipeline
- [ ] Implement semantic retrieval with source references
- [ ] Evaluate retrieval quality

## Phase 6 — AI Incident Investigation
- [ ] Set up Ollama with a suitable local LLM
- [ ] Collect incident alert, metrics, logs, and RAG context
- [ ] Implement AI investigation report generation
- [ ] Enforce separation of confirmed facts vs. hypotheses (no invented evidence)

## Phase 7 — Controlled Automated Recovery
- [ ] Design allowlisted recovery action framework
- [ ] Implement controlled actions (service restart, rollback where supported)
- [ ] Add human-in-the-loop approval flow
- [ ] Record audit logs for every action and result
- [ ] Verify recovery using `/health` and Prometheus metrics
- [ ] Add cooldowns/guards to prevent unsafe recovery loops

## Phase 8 — GitHub Integration and CI/CD
- [ ] Initialize Git repository and connect to GitHub
- [ ] Configure GitHub Actions (linting, unit tests, Docker build)
- [ ] Track deployment versions and history
- [ ] Correlate incidents with recent deployments
- [ ] Implement deployment health checks and approved rollback workflow

## Phase 9 — Rootly Dashboard
- [ ] Build UI to list incidents (status, severity, timeline)
- [ ] Display AI investigation reports and RAG sources
- [ ] Display recommended recovery actions and approval controls
- [ ] Display action execution logs and verification status

## Phase 10 — Testing, Security, and Deployment
- [ ] Perform integration and end-to-end failure-to-recovery testing
- [ ] Simulate multiple failure scenarios
- [ ] Secure secrets and API endpoints
- [ ] Add audit logs and access controls
- [ ] Finalize deployment/operations documentation and demo

