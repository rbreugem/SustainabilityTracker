# Sustainability Tracker (MVP) [![CI](https://github.com/rbreugem/SustainabilityTracker/actions/workflows/ci.yml/badge.svg)](https://github.com/rbreugem/SustainabilityTracker/actions/workflows/ci.yml)

Agentic AI-powered system to monitor competitors' sustainability claims, extract structured facts with provenance, and generate executive snapshot reports (PDF/PPTX/CSV).

This repo contains the scaffold for the MVP described in docs/requirements.md and docs/technical-design.md.

Status: Sprint 0 (scaffold, CI, dev env, seed data)

Contents
- services/backend: API and business logic
- services/worker: background jobs (ingest, parse, embed, extract)
- web: minimal web UI
- infra: IaC and deployment manifests
- docs: requirements, design, tasks, examples
- tests: unit and integration tests

Quick start (local dev)
1) Prereqs
- Docker Desktop 4.x+
- Python 3.10+ and Node 18+ (planned)
 - uv (optional) — optional package manager (e.g., uvpkg). You may use `uv` as an alternative to `pip`/`npm` for managing local dev tools.
- Git and pre-commit

2) Install pre-commit hooks
- pip install pre-commit  (or use your preferred package manager such as `uv`)
- pre-commit install

3) Create a local .env from template
- cp .env.example .env
- Edit credentials as needed (local only)

4) Start dev dependencies
- docker compose -f docker-compose.dev.yml up -d
- Brings up Postgres, MinIO (S3), and Redis

5) Next steps
- See docs/tasks.md for active sprint tasks
- See docs/dev-setup.md for local development guide and secrets handling

Architecture snapshot
See docs/technical-design.md for full details. High-level components:
- Ingestion connectors (IR/EDGAR/RSS/NGO) -> Object store + Postgres
- Parser/OCR -> parsed text with provenance
- Embeddings & Retrieval -> vector DB for RAG
- Extractor (LLM) -> structured claims and evidence
- API + Web UI -> dashboards, review queue, chat, and reports
- Report generator -> PDF/PPTX/CSV using templates

CI
- GitHub Actions runs pre-commit on PRs and main
- Nightly job placeholder for heavier tests (to be enabled as code lands)

Security & compliance
- SSO via OIDC (planned), RBAC in backend
- Secrets via .env for local only; use a secrets manager in CI/prod

Contributing
- Branch names: feature/T1-4a-crawler, chore/T0-2-ci, fix/…
- One PR per task with acceptance criteria from docs/tasks.md

License
- TBD
