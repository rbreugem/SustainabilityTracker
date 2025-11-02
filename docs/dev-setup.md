# Local development setup

This guide describes how to run the MVP dependencies locally on your machine and how to handle secrets safely during development.

Prerequisites
- Docker Desktop 4.x+
- Python 3.10+ (optional until backend code lands)
- Node.js 18+ (optional until web code lands)
- Git and pre-commit

Steps
1) Clone and prepare
- git clone https://github.com/rbreugem/SustainabilityTracker.git
- cd SustainabilityTracker
- pip install pre-commit && pre-commit install

2) Environment variables
- cp .env.example .env
- Edit .env to suit local needs. Do NOT commit real credentials.

3) Start services
- docker compose -f docker-compose.dev.yml up -d
- Services:
  - Postgres: localhost:5432 (user st / stpassword)
  - MinIO (S3): http://localhost:9000 (console http://localhost:9001)
  - Redis: localhost:6379
- Create initial MinIO bucket is automated by create-minio-bucket service.

4) Verify
- docker ps
- psql -h localhost -U st -d st -c "select 1" (optional if psql installed)
- Visit http://localhost:9001 and log in with MINIO_ROOT_USER/MINIO_ROOT_PASSWORD

Secret handling (local vs CI/prod)
- Local dev uses a .env file that is ignored by git (.gitignore). Do not put real production secrets in .env.
- For CI and production, use a secret manager (e.g., GitHub Actions secrets, Azure Key Vault, AWS Secrets Manager, GCP Secret Manager).
- Never commit credentials, tokens, API keys, or private data to the repository.
- Rotate any credentials used for demos or testing.

Branching & PR policy
- Branch names: feature/<task-id>-<slug>, chore/<slug>, fix/<slug>
- One task per PR with acceptance criteria copied from docs/tasks.md
- CI must pass before merge to main

Troubleshooting
- Port conflicts: adjust host ports in docker-compose.dev.yml
- MinIO bucket not visible: ensure create-minio-bucket finished; re-run compose
- Windows: run commands in PowerShell or WSL; Docker Desktop is recommended

Next
- See docs/tasks.md (Sprint 0 and Sprint 1) for what to build next
