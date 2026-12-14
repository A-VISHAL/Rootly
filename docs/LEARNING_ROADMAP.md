# Rootly — Learning Roadmap

This roadmap explains the engineering concepts, tools, and practical skills you will learn in each phase of building **Rootly** on Linux Mint.

---

### Phase 0 — Project Planning and Architecture
- **What you will learn:** How to scope a real-world engineering project, separate deterministic systems from AI components, write architecture documentation, and plan incremental milestones.
- **Key takeaway:** Good architecture prevents an AI project from turning into fragile spaghetti code.

### Phase 1 — Application Development (Python & FastAPI)
- **What you will learn:** Building REST APIs with FastAPI, Pydantic data validation, structured JSON logging, exposing `/health` and `/metrics` endpoints, and writing unit tests with `pytest`.
- **Key takeaway:** Observability starts inside the application—if your app doesn't emit metrics and structured logs, monitoring tools can't help you.

### Phase 2 — Dockerization (Docker & Docker Compose)
- **What you will learn:** Writing clean `Dockerfile`s, managing environment variables, orchestrating services with `docker-compose.yml`, and configuring container healthchecks.
- **Key takeaway:** Containers ensure your app runs the exact same way on your laptop as it does in CI/CD or production.

### Phase 3 — Monitoring and Observability (Prometheus, Loki, Grafana)
- **What you will learn:** How pull-based metrics scraping works (Prometheus), how log aggregation works (Loki), PromQL/LogQL basics, and building the "Four Golden Signals" dashboards in Grafana (latency, traffic, errors, saturation).
- **Key takeaway:** Metrics tell you *something is wrong*; logs tell you *what happened*.

### Phase 4 — Incident Detection and Alerting
- **What you will learn:** Writing Prometheus alert rules (`for` duration, thresholds), routing alerts with Alertmanager, building webhook receivers, and deduplicating noisy alerts using fingerprints.
- **Key takeaway:** Alerting must be deterministic and deduplicated so engineers aren't flooded with duplicate pages.

### Phase 5 — RAG Knowledge System (ChromaDB & Embeddings)
- **What you will learn:** Document chunking strategies, text embeddings, vector similarity search in ChromaDB, source citation tracking, and evaluating whether retrieval actually returns useful runbooks.
- **Key takeaway:** RAG grounds an LLM in your team's real documentation instead of generic internet guesses.

### Phase 6 — AI Incident Investigation (Ollama & Prompt Engineering)
- **What you will learn:** Running local LLMs with Ollama, structured prompt design, grounding LLM outputs in real metrics/logs, and enforcing guardrails so the model separates confirmed facts from hypotheses.
- **Key takeaway:** AI is an investigator and assistant—never the source of truth for system health.

### Phase 7 — Controlled Automated Recovery
- **What you will learn:** Designing safe automation (allowlists, human-in-the-loop approvals, audit trails, cooldowns/circuit breakers) and post-action verification using health checks and metrics.
- **Key takeaway:** Unchecked auto-remediation can make an outage worse; safe SRE automation always verifies its own work.

### Phase 8 — GitHub Integration and CI/CD (Git & GitHub Actions)
- **What you will learn:** Git branching workflows, writing GitHub Actions workflows for linting, testing, and Docker builds, and correlating incidents with recent deployments ("what changed right before it broke?").
- **Key takeaway:** Most production incidents are caused by a recent change—connecting CI/CD to incident management speeds up root-cause analysis.

### Phase 9 — Rootly Dashboard
- **What you will learn:** Building an operator-focused UI that surfaces incident timelines, AI analysis, RAG citations, and approval workflows clearly.
- **Key takeaway:** A great SRE tool reduces cognitive load during high-stress incidents.

### Phase 10 — Testing, Security, and Deployment
- **What you will learn:** End-to-end chaos/failure testing, securing API endpoints and secrets, audit logging, and presenting an end-to-end technical demo.
- **Key takeaway:** A project is only production-ready when it is tested under failure, secured, and reproducible by someone else.

