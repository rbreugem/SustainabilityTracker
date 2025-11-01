# Technical Design: Competitive Sustainability Tracker

## Purpose
This document describes the architecture, components, data flows, API contracts, infra and security choices for the Competitive Sustainability Tracker (uses agentic AI under the hood). It is scoped for the MVP described in `docs/requirements.md`.

## High-level architecture

- Ingest & Parse Layer
  - Crawlers & Source Connectors: domain crawlers, RSS/news connectors, PDF fetcher, and third-party API connectors.
  - OCR & Parser Workers: handle scanned PDFs and extract structured text (Tesseract/Cloud OCR).
  - Preprocessor: remove boilerplate, normalize dates/numbers, basic NLP heuristics.
  - Source connector details:
    - Company IR / Sustainability pages: HTML crawler + PDF fetcher; detect change via ETag/Last-Modified; store raw snapshots.
    - Regulatory connectors: EDGAR (US) and Companies House (UK) API integrations for filing ingestion and parsing.
    - News & trade press: RSS + NewsAPI/GDELT connectors with deduplication by content hash.
    - NGO & standards bodies: periodic fetch of standard reports (CDP/GRI) and specialized parsers.
    - Social media: prioritized account monitoring via X/Twitter API for verified company accounts (treat as low-to-medium trust).
    - Commercial ESG providers: connector adapters for licensed APIs (MSCI, Refinitiv) when available.
  - Paywall & legal handling: detect paywalled content and record metadata only unless explicit permission exists; respect robots.txt and rate limits.
  - Language & translation: detect source language; store original text and optionally translated text for retrieval and extraction; track translation confidence.
  - Deduplication & canonicalization: content hashing and URL canonicalization; maintain document fingerprint to avoid duplicate processing.
  - Provenance capture: store HTTP headers, fetch timestamp, raw payload path, and parser/OCR confidence in SourceDocument records.

- Storage & Indexing
  - Object store (S3-compatible) for raw documents and parsed outputs.
  - Postgres for structured metadata (companies, sources, claims, users, audit logs).
  - Vector DB for embeddings/retrieval (Pinecone, Milvus, or self-hosted FAISS with persistence).

- Embedding & Retrieval
  - Embedding service: compute embeddings for parsed document chunks (configurable provider).
  - Retriever API: similarity search + metadata filtering to return candidate evidence snippets for RAG.

- Agent / Orchestration
  - Scheduler & Worker Pool: scheduled scanning jobs per-competitor with configurable cadence (cron/delay) using a job queue (e.g., Celery, RQ, or Prefect).
  - Agent runtime: orchestration component that runs monitoring flows, calls ML extraction & summarization models, and writes ExtractedClaim records.
  - Human-in-the-loop queue: pending claims assigned for verification.

- Application API & Dashboard
  - REST API (backend) serving the dashboard and integrations.
  - Web UI: company list, company detail, evidence viewer, alerts, chat/QA interface (RAG-powered), report creator and schedule UI.

- Reporting subsystem
  - Report generator service: render templates to PDF/PPTX/CSV using a template engine (e.g., Pandoc, WeasyPrint, python-pptx, or headless browser rendering) and allow scheduled or ad-hoc snapshots.
  - Storage for generated reports (object store) with access controls and audit logs.

- Auth & Security
  - Identity provider integration (OIDC/SAML) for SSO; JWT access tokens for API; RBAC enforcement in backend; secrets in a secret manager.

- Observability
  - Centralized logging (ELK or cloud provider logging), metrics (Prometheus + Grafana), error tracking (Sentry).

## Component responsibilities

- Crawler & Connectors
  - Responsibility: discover and fetch public documents for configured domains and sources.
  - Notes: honor robots.txt and rate limits; configurable domain list per organization.

- Parser & OCR
  - Responsibility: convert PDFs and HTML into clean text chunks; extract basic metadata (title, date, authors).
  - Notes: store OCR confidence; tag low-confidence pages for manual review.

- Preprocessor
  - Responsibility: chunk documents, strip ads/menus, normalize whitespace and encodings, compute chunk metadata (source, page, offset).
  - Additional responsibilities: canonicalize dates, normalize units, detect tables and extract as structured data where possible, and mark low-confidence OCR pages.

- Embedder
  - Responsibility: compute embeddings for text chunks using configured embedding model; batch uploads to vector DB.
  - Note: embeddings pipeline should support incremental upserts and backfill for new models; include dedupe check to avoid duplicate chunks.

- Retriever
  - Responsibility: given a query, return top-N evidence chunks with metadata for RAG and UI citations.

- Extractor (LLM-based)
  - Responsibility: classify and extract commitments/targets/metrics from retrieved evidence; produce structured ExtractedClaim objects with normalized fields and confidence.
  - Notes: decouple extraction model and summarization model so low-cost models can handle simple classification.

- Agent runtime (Orchestrator)
  - Responsibility: coordinate scanning runs, call retriever+extractor, upsert ExtractedClaims, create alerts, and push results to verification queue.
  - Autonomy rules: never publish externally without human approval; only create draft snapshot reports for review unless approved.
  - Scheduling: support per-company and per-source cadence configured by users (cron expressions or presets) and detect source changes to trigger immediate re-ingest.
  - Throttling & retry: per-domain throttling, exponential backoff on HTTP errors, and retry policies for connector failures.

- API & Dashboard Backend
  - Responsibility: enforce auth/RBAC, surface findings, support claim verification workflows, run chat/RAG queries, and produce reports.

- Report Generator
  - Responsibility: format findings into executive-friendly documents (PDF/PPTX/CSV), apply templates, and attach evidence citations and full provenance.

## Data model (detailed)
Provide JSON-like schemas for core records (abbreviated):

- Company
```
{ "id": "uuid", "name":"string", "domain":"string", "industry":"string", "region":"string", "created_at":"timestamp" }
```

- SourceDocument
```
{ "id":"uuid", "company_id":"uuid", "url":"string", "fetch_ts":"timestamp", "mime":"string", "raw_s3_path":"string", "parsed_text":"text", "ocr_confidence":"float" }
```

- ExtractedClaim
```
{ "id":"uuid", "company_id":"uuid", "claim_text":"string", "claim_type":"commitment|target|metric|other", "normalized_value":{ "type":"percent|date|count|text","value":... }, "confidence":0.0-1.0, "provenance":[{"doc_id":"uuid","offset":int}], "status":"pending|verified|rejected", "created_by":"agent|user", "created_ts":"timestamp" }
```

- Report
```
{ "id":"uuid", "title":"string", "template":"string", "company_ids":["uuid"], "generated_by":"user|agent", "s3_path":"string", "format":"pdf|pptx|csv", "created_ts":"timestamp" }
```

- User
```
{ "id":"uuid", "email":"string", "name":"string", "role":"admin|analyst|reviewer|reader", "org_id":"uuid" }
```

- AuditLog
```
{ "id":"uuid", "actor":"user|service", "action":"string", "target_type":"string", "target_id":"uuid", "meta":{}, "ts":"timestamp" }
```

## API contracts (selected endpoints)

- Auth
  - POST /api/auth/login (handled via OIDC redirect in web flows)
  - GET /api/auth/profile -> { user }

- Companies
  - GET /api/companies -> list companies (filters: org, industry)
  - POST /api/companies -> create company (admin)
  - GET /api/companies/{company_id} -> company detail

- Documents & Evidence
  - GET /api/companies/{company_id}/documents -> list docs
  - GET /api/documents/{doc_id} -> raw metadata & snippet

- Claims
  - GET /api/companies/{company_id}/claims -> list claims (filters: status, type)
  - POST /api/claims/{claim_id}/verify -> { action: verify|reject, note }

- Reports
  - POST /api/reports -> { template, company_ids, format, schedule? } -> creates report job
  - GET /api/reports/{id} -> metadata + download URL (signed)

- Chat / RAG
  - POST /api/chat/query -> { query, company_id? } -> { answer, citations: [{ doc_id, offset }] }

- Admin
  - POST /api/ingest/sync -> trigger immediate re-scan (admin only)
  - POST /api/companies/{company_id}/crawl -> schedule immediate crawl

Auth: all endpoints require JWT bearer tokens; RBAC enforced by middleware.

## Data flow (end-to-end)
1. User or scheduler triggers crawl for a company domain.
2. Crawler fetches pages & PDFs and stores raw objects in object store; creates SourceDocument records in Postgres.
  - Crawler stores ETag/Last-Modified and content-hash to detect changed documents; snapshots are stored for provenance and rollback.
3. Parser/OCR extracts text and writes parsed_text back to SourceDocument.
4. Preprocessor chunks document text; embedder produces embeddings for chunks and upserts to Vector DB.
  - If a chunk already exists (by fingerprint) skip embedding to save cost; changed chunks cause re-embedding and retriever index update.
5. Agent runtime, on schedule, runs extractor flows that query Retriever for candidate chunks, calls the Extractor (LLM) to produce ExtractedClaims, and writes them to Postgres with provenance.
6. ExtractedClaims with low confidence are flagged for human review; higher-confidence claims can be auto-suggested but remain pending until verified (configurable).
7. Verified claims update company dashboards, trigger alerts, and are available for report generation.
8. Report generator consumes claims and documents, applies template, stores generated artifact in object store, and records Report metadata.

## Authentication & authorization design
- Use OIDC (preferred) or SAML integration for corporate SSO.
- Backend issues short-lived JWTs for API access; refresh tokens stored securely with rotation.
- RBAC enforced in backend service using role claims inside JWTs.
- Admin UI for mapping SSO groups -> application roles.
- Service accounts for scheduled jobs with client credentials grant; rotate client secrets regularly.

## Report generation design
- Template system: store templates as HTML/CSS or PPTX templates. For HTML->PDF use headless Chromium (Puppeteer/Playwright) or WeasyPrint; for PPTX use python-pptx.
- Data inputs: compiled list of claims + evidence snippets + executive summary generated by LLM.
- Human review: scheduled or ad-hoc reports are created as drafts and require a reviewer to approve before distribution.
- Delivery: provide signed download URLs and optionally push to configured channels (email/Slack) only after manual approval.

## Connector & crawler operational notes
- Respect robots.txt and per-domain crawl-rate limits; implement polite crawling with per-domain queues.
- Use conditional requests (If-None-Match / If-Modified-Since) to avoid re-downloading unchanged documents.
- Maintain a domain connector configuration (seeds, allowed paths, disallowed paths, custom headers, auth if needed).
- For scanned PDFs and images, compute OCR confidence and surface low-confidence pages for manual review.
- Maintain a separate index for archived versions (Wayback/Common Crawl integration) to detect removed/changed claims.


## Model & cost considerations
- Extraction: use a smaller, cheaper model (or tuned instruction) for classification/extraction; run in batch.
- Summarization & executive summary: use a larger model for higher-quality output when generating reports or answering complex queries.
- Embeddings: use a cost-effective embedding model; consider local open-source models if cost becomes high.
- Throttling: limit LLM calls per org and provide usage quota reporting.

## Scaling & availability
- Stateless API services behind autoscaling load balancer.
- Workers horizontally scalable; vector DB sizing for retrieval latency.
- Use job queues and backoff/retry for network or model provider failures.

## Security & compliance
- Encrypt TLS everywhere, store secrets in a secret manager, encrypt sensitive DB fields as needed.
- Retention & deletion: support data retention policies and the ability to remove documents/claims on request.
- Compliance logging: detailed audit logs for model outputs, approvals, and report generation.

## Testing & validation
- Unit tests for parsers, extractors (with mocked LLMs), and API endpoints.
- Integration tests: end-to-end ingest -> extract -> verify flow with sample documents.
- Model evaluation: validation datasets to measure precision/recall on extracted claims; thresholding for auto-verify.
- E2E tests for report generation and download flows.

See `docs/claim_examples.md` for labeled claim examples and JSON-shaped extraction samples to use in test fixtures and model validation.

## Operational runbook (brief)
- On new org onboarding: configure SSO, add initial competitor seed list via chat onboarding, set scan frequencies.
- If ingestion fails: inspect crawler logs, re-run the crawl for affected domain.
- If vector DB falls behind: pause new ingestion, backfill embeddings in batches.

## Next steps
- Create `docs/tasks.md` with prioritized implementation tasks and estimates (I'll draft this next).
- Scaffold repository layout and create initial backend service, auth wiring, and ingestion worker.

---

If this looks good I will create `docs/tasks.md` describing sprint-sized tasks (scaffold, ingest pipeline, parsing, embedding pipeline, extractor, agent runtime, UI endpoints, reporting, auth, tests, CI/CD). Otherwise tell me any changes or constraints (preferred providers, mandated libraries, or corporate policies) and I will update the design.
