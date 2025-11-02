# Tasks & Sprint Plan: Competitive Sustainability Tracker

This document breaks the work required for the MVP into prioritized tasks, estimates, acceptance tests, and suggested sprint groupings. Each task is sized for a small team (1-3 engineers) and includes minimal tests and CI guardrails. The plan below is aligned to `docs/requirements.md` and `docs/technical-design.md` and includes operational, security, and testing tasks needed for a reproducible MVP.

Notes on estimates
- Estimates are intentionally conservative for an MVP prototype. Units: days (1 day = 8 hours). Adjust as team velocity becomes clearer. Tasks are written to be small and reviewable; larger items are split into sub-tasks where useful.

Sprint 0 — Repo scaffold, policy & seed data (1 week)
- [ ] T0.1 Repo scaffold & README (0.5d)
  - Create repository layout: services/backend, services/worker, web/, infra/, docs/, tests/.
  - Add README with quick start and architecture overview snippets from `docs/technical-design.md`.
  - Acceptance: repo has README and skeleton directories.

 - [x] T0.2 Basic CI (1.0d)
  - Add GitHub Actions: run lint, format, unit tests on PR; add a gated nightly job for heavier integration tests.
  - Acceptance: PR triggers CI; failing tests block merge.
  - Status: Completed

 - [ ] T0.3 Dev environment, secrets guidance & .env.example (0.5d)
  - Add `.env.example`, `docker-compose.dev.yml` for local components (Postgres, MinIO, Redis), and a short doc on secret handling (use OS/secret manager in CI).
  - Acceptance: developer can bring up core services locally.

 - [ ] T0.4 Seed sources CSV + sample data (0.5d)
  - Add `docs/sources.csv` template and populate with 5 example competitors (IR URL, EDGAR ID, preferred language, notes).
  - Acceptance: CSV template exists and can be imported by onboarding flows.

Sprint 1 — Core infra, auth, storage, and ingestion plumbing (2-3 weeks)
- [ ] T1.1 Postgres schema + DB migrations (1.0d)
  - Models: Company, SourceDocument, ExtractedClaim, User, AuditLog, Report metadata, ClaimFingerprint.
  - Add migrations (Alembic/Flask-Migrate or equivalent) and DB health endpoint.
  - Acceptance: migrations apply and tests can create/read sample records.

 - [ ] T1.2 Auth wiring (OIDC) + RBAC basic (2.0d)
  - Implement OIDC login flow skeleton (redirect + callback) and local dev fallback (mock auth) for early dev.
  - Implement roles (admin, analyst, reviewer, reader) and middleware enforcement; admin mapping UI for SSO groups.
  - Acceptance: web UI can login (OIDC or mock), and endpoint access enforces roles.

 - [ ] T1.3 Object store & file metadata plumbing (1.0d)
  - Integrate S3-compatible object store (MinIO for dev) for raw docs; store keys in `SourceDocument.raw_s3_path` and maintain content-hash and ETag.
  - Acceptance: system can upload & retrieve a test PDF.

 - [ ] T1.4 Connector family (split into focused sub-tasks)
  - [ ] T1.4a Company IR & PDF fetcher (2.0d): crawl IR pages, extract PDF links, download PDFs with conditional requests and store SourceDocument.
  - [ ] T1.4b Regulatory connectors (EDGAR + UK NSM + initial EU OAMs) (3.0d total, can split):
    - [ ] T1.4b.1 EDGAR (US SEC): fetch new filings by CIK; download primary documents; parse filing metadata.
    - [ ] T1.4b.2 UK NSM (FCA National Storage Mechanism): ingest regulated information (annual reports, RNS-linked docs).
    - [ ] T1.4b.3 Germany OAM (Bundesanzeiger/Unternehmensregister): fetch ESEF/regulated disclosures.
    - [ ] T1.4b.4 Netherlands OAM (AFM OAM – Storage of Regulated Information): ingest regulated disclosures for Dutch issuers.
    - Note: Respect each registry's rate limits/robots and include descriptive User-Agent; add feature flags per source.
  - [ ] T1.4c News & RSS connector (1.5d): ingest RSS feeds and use NewsAPI/GDELT where available; dedupe by content hash.
  - [ ] T1.4d NGO & standards feed connector (1.0d): periodic fetch of CDP/GRI/standards publications.
  - [ ] T1.4e Social media connector (1.5d, optional MVP): prioritized account monitoring via X/Twitter API for verified accounts; treat as low trust and require corroboration.
  - Acceptance: connectors create `SourceDocument` records with provenance and metadata; tests mock sources and verify ingestion. Regulatory connectors are feature-flagged and can be enabled per org; at least one filing per registry is successfully ingested in tests.

 - [ ] T1.5 Parser & OCR worker (2.0d)
  - Extract text from PDFs (pdfminer or similar), detect scanned pages and run OCR (Tesseract or cloud OCR), store `parsed_text`, `ocr_confidence`, and page offsets.
  - Acceptance: parsed_text appears on SourceDocument; OCR confidence recorded when OCR used.

 - [ ] T1.6 Language detection & translation pipeline (1.0d)
  - Detect document language; for non-English create a translated text stored separately (optional in MVP) and record translation confidence in provenance.
  - Acceptance: language tag present and translated_text stored when enabled.

Sprint 2 — Indexing, embeddings, retrieval, extractor, and claim pipeline (2-3 weeks)
- [ ] T2.1 Chunker, fingerprinting & embedding pipeline (2.0d)
  - Chunk parsed text, compute fingerprints to avoid duplicates, batch embeddings, and upsert to vector DB with chunk metadata.
  - Add batching and backfill support for re-indexing when models change.

 - [ ] T2.2 Retriever API & RAG prompt assembly (1.5d)
  - Implement retriever endpoint (top-N search with metadata filters) and RAG prompt assembly utilities.

 - [ ] T2.3 LLM-based extractor service & schema validation (2.5d)
  - Build extraction service with prompt schema enforcement and JSON schema validator; mockable for tests.
  - Add quick feedback loop for prompt tuning using `docs/claim_examples.md` examples.

 - [ ] T2.4 Claim upsert, dedupe, and pending workflow (1.5d)
  - Upsert ExtractedClaim records (dedupe by fingerprint), compute evidence-quality score, queue low-confidence claims for review.

 - [ ] T2.5 Labeled dataset & test fixtures (1.0d)
  - Export examples from `docs/claim_examples.md` as JSONL/CSV test fixtures for unit tests and model validation (start with 30–50 examples).

Sprint 3 — API, UI, chat, reporting, and RBAC polish (2-3 weeks)
- [ ] T3.1 Core REST API (2.0d)
  - Implement endpoints per API contract: companies, documents, claims, reports, chat/query. Include RBAC checks and pagination.

 - [ ] T3.2 Minimal web UI (React) (3.0d)
  - Pages: login, companies list, company detail (claims + evidence list), pending claims review UI, basic chat box for queries.
  - Include quick actions: Verify, Reject, Add note, Create report draft.

 - [ ] T3.3 Snapshot report generator & templates (2.0d)
  - Implement report job that composes an executive summary (LLM), includes claims and evidence, and produces PDF/PPTX/CSV using a template engine.
  - Add report job queue, preview draft flow, and storage of artifacts.

 - [ ] T3.4 Onboarding chat flow & seed import (1.5d)
  - Implement chat-based onboarding that suggests competitors from a seed list and allows CSV import of `docs/sources.csv`.

Sprint 4 — Ops, CI, security, privacy, and scaling (2 weeks)
- [ ] T4.1 Monitoring, logging, and alerting (1.0d)
  - Add Sentry, Prometheus metrics, dashboards, and alerts for ingestion failures, queue backlogs, and LLM errors.

 - [ ] T4.2 E2E integration tests & model evaluation harness (2.0d)
  - Build harness for ingest -> parse -> embed -> extract -> verify flows with staged sample docs; run in CI nightly and produce precision/recall reports.

 - [ ] T4.3 Security review, secrets & auth hardening (1.5d)
  - Enforce secure session handling, refresh token rotation, MFA for admin, secrets in manager, and a brief threat model review.

 - [ ] T4.4 Data retention, deletion, backup & restore (1.5d)
  - Implement retention policies, ability to delete SourceDocuments/Claims on request, backup schedules for Postgres and object store, and basic restore playbook.

 - [ ] T4.5 Infra-as-Code & deployment manifests (2.0d)
  - Add Terraform or cloud templates and k8s manifests (or Helm) for core services, and a deployment README. Include staging and prod overlays.

Optional / Later tasks (post-MVP)
- Integrate commercial ESG data providers (MSCI, Refinitiv) — depends on licensing.
- Advanced entity resolution & knowledge graph for cross-company relationships.
- Scheduled snapshot distribution (email/Slack) after approval flows and templated recipients lists.
- Auto-verify thresholds & safe automation rules (opt-in per org).

Task IDs & mapping to repo work
- Use branch names: feature/T1-4-embedder, feature/T1-4b-edgar, feature/T3-3-reports, chore/T0-2-ci, etc.
- Create one PR per task with linked issue and acceptance criteria copied from this doc.

Tests & CI expectations
- Unit tests for new logic; integration tests for end-to-end flow where practical.
- CI: run unit tests and lint on PRs; run critical integration smoke tests; schedule nightly full integration & model evaluation.

Acceptance criteria & definition-of-done (for each task)
- Code merged + tests passing in CI.
- Documentation updated (task README or `docs/` files).
- DB migrations provided when schema changes are introduced.
- Manual verification instructions included in PR for reviewers.

Risks & mitigations
- LLM costs: batch extraction, use smaller models for classification, quota controls and budget alerts.
- Paywalled content: do not ingest without permissions; record paywall metadata.
- False positives/hallucinations: require human-in-the-loop verification for critical claims; set conservative auto-verify thresholds.

Estimated overall timeline (MVP): 8–12 weeks with a small team (2 engineers + 1 designer/analyst). Can compress if team scales.

Sprint completion status (current)
---------------------------------

Below is a concise, editable view of progress across the sprints defined in this document. I computed the counts from the task headings in this file; please update the completed counts (or check the sub-task checkboxes) as you finish work so the percentages remain accurate. If you prefer, tell me which tasks/PRs are done and I will update this file for you.

- Sprint 0 — Repo scaffold, policy & seed data (1 week)
  - Tasks: 4 (T0.1 → T0.4)
  - Completed: 1
  - Progress: 25%  
  - Notes: Mark individual T0.x items complete as you finish them. Example: `- [x] T0.1 Repo scaffold & README`

- Sprint 1 — Core infra, auth, storage, and ingestion plumbing (2-3 weeks)
  - Tasks: 10 (T1.1, T1.2, T1.3, T1.4a-e, T1.5, T1.6)
  - Completed: 0
  - Progress: 0%

- Sprint 2 — Indexing, embeddings, retrieval, extractor, and claim pipeline (2-3 weeks)
  - Tasks: 5 (T2.1 → T2.5)
  - Completed: 0
  - Progress: 0%

- Sprint 3 — API, UI, chat, reporting, and RBAC polish (2-3 weeks)
  - Tasks: 4 (T3.1 → T3.4)
  - Completed: 0
  - Progress: 0%

- Sprint 4 — Ops, CI, security, privacy, and scaling (2 weeks)
  - Tasks: 5 (T4.1 → T4.5)
  - Completed: 0
  - Progress: 0%

How to keep this up to date
- Edit this section directly and increment the "Completed" numbers and re-calc progress.
- Prefer editable checkboxes? I can convert each T* line into `- [ ]` checkboxes and update them programmatically when you give me status or when PRs are merged.
- Want automatic derivation from issues/PRs? I can add a small script to compute completion from GitHub issues/labels or from branch names if you want — tell me which source-of-truth to use.

Next steps (pick one or more)
1. Scaffold backend service (create initial package, migrations, and sample models for T0.1 + T1.1).
2. Create GitHub issues for top-priority tasks (I can generate issue content).
3. Start the T1.4a crawler prototype for a single company domain and run locally.

Which would you like me to start with? I can scaffold the backend and open branches now.