# Requirements: Competitive Sustainability Tracker (uses agentic AI)

## Short summary
An application that uses agentic AI under the hood to continuously track, extract, and summarize sustainability commitments and performance of a set of target competitor organizations for sustainability managers and analysts. The app will surface changes, compare commitments, and generate concise evidence-backed reports and alerts.

## Primary users / personas
- Sustainability Manager
  - Needs regular summaries and alerts about competitor commitments and performance.
  - Wants evidence and references (links, excerpts) to verify claims.
- Sustainability Analyst
  - Wants ad-hoc queries, deeper drilldowns, trend analysis and downloadable data for reporting.

## High-level goals
- Detect and record sustainability commitments and measurable targets from competitor sources (reports, press releases, web pages, filings).
- Track progress indicators and update derived metrics when evidence appears (or is missing).
- Provide clear audit trail and references for every detected claim.
- Issue alerts when a competitor updates pledges or releases new sustainability reports.

## Scope / MVP (what we'll build first)
- Backend ingestion pipeline to crawl/ingest public sources for a configurable list of competitor domains and official publications.
- Document store + retrieval layer for evidence (RAG-ready index, e.g., vector DB).
- Agent runtime that runs scheduled monitoring flows, extracts commitments and metrics, and generates candidate findings.
- Web-based dashboard (minimal) for viewing tracked companies, latest findings, and evidence links. Simple query/chat box for analysts to ask follow-ups.
- Audit logs for actions and extracted claims.
 - Snapshot report generation: create downloadable, presentation-ready snapshot reports (PDF/PPTX/CSV) with executive summaries, key changes, evidence citations, and export templates for directors/board.
 - Chat-based onboarding flow for admins/analysts to surface and add key competitors to the tracking list during setup.
 - UI controls to configure scan cadence (frequency) per competitor or source group.

Out of scope for MVP:
- Automated public-facing messaging (no emails/posts without explicit human approval)
- Full-scale ML model fine-tuning (we'll use retrieval augmented prompts + LLMs initially)

## Capabilities & allowed actions
- Read: crawl websites, fetch PDFs, read reports from configured sources, read API results from allowed integrations.
- Extract: parse text to find commitments, dates, numeric targets (e.g., "net-zero by 2040", "reduce emissions by 30% by 2030").
- Store: index raw evidence and extracted structured claims into DB with provenance metadata.
- Notify: create alerts in-app or send to configured channels (only after human opt-in and with approval flows).
- Human-in-the-loop: any action that could publicly communicate on behalf of the organization or modify tracked targets requires explicit human confirmation.

## Interactions / UI
- Primary UI: web dashboard with:
  - List of tracked competitors and status snapshot.
  - Company detail page with extracted commitments, evidence list, and timelines.
  - Alerts feed and manual verification workflow.
  - Simple chat/QA box to ask about a company's commitments (RAG-powered answers with evidence citations).
  - Snapshot report creator: generate one-off or scheduled snapshot reports for selected companies or the whole tracked set. Reports include an executive summary, recent changes, top claims, and direct evidence links; output formats: PDF, PPTX, CSV.
  - Report templates and scheduling: users can pick a template (executive, technical, board) and schedule periodic snapshots to be generated and downloaded or delivered to configured channels after human review.
  - Chat-based setup: during initial setup or when adding new targets, users can interact with a conversational assistant that suggests candidate competitors (based on a company name, industry, or seed list) and add them to the tracking list.
  - Frequency controls: users can set the frequency of scheduled scans (daily, weekly, custom cron) per competitor or group via the UI or chat.
- API: internal REST API for querying findings and evidence for integration with BI tools.

## Inputs & data sources
- Public websites and press pages on a configured list of domains.
- PDFs (annual reports, sustainability reports) scraped and OCRed as needed.
- RSS feeds, news APIs, and social media (optional later).
- Optional integrations: GitHub (for open-source sustainability engineering projects), SEC filings, third-party ESG datasets (Refinitiv, MSCI) if available.

## Priority sources and recommended handling
To achieve high coverage and trustworthy evidence, prioritize the following source types (in order):

1. Company-owned official channels (highest trust)
  - Investor Relations pages, Sustainability/ESG pages, Press Releases, Annual & Sustainability Reports (PDFs), Corporate blogs.
  - Handling: crawl HTML and fetch PDFs; store raw PDFs and parsed text; OCR scanned PDFs; preserve page-level provenance.

2. Regulatory & filing systems
  - SEC EDGAR / 10-K, 20-F, Form 8-K (US); Companies House (UK); regional filing registries.
  - Handling: prefer official APIs and structured extracts where available; parse numeric tables in filings.

3. Primary reports & standards bodies
  - CDP, GRI, TCFD/ISSB disclosures and similar standardized reports.
  - Handling: parse standard formats and treat as high-quality evidence.

4. Major news outlets & trade press
  - Financial press and reputable industry media for timely announcement coverage.
  - Handling: subscribe via RSS/APIs, dedupe articles, capture metadata.

5. NGO / watchdog / research organizations
  - Independent analyses and critiques (e.g., NGOs, think tanks).
  - Handling: useful for third-party verification and negative signals.

6. Third-party ESG data providers (commercial)
  - MSCI, Refinitiv, Sustainalytics, Bloomberg ESG if licensed.
  - Handling: integrate via paid APIs; use structured data to augment extraction.

7. Social media & executive channels
  - Company Twitter/X, CEO LinkedIn posts, corporate social feeds.
  - Handling: treat as low-to-medium trust; require corroboration before marking as verified.

8. Job postings, supplier reports, procurement docs
  - Operational signals (hiring, supplier commitments).

9. Presentations, slide decks, investor presentations
  - Often PDF/slide files: OCR/slide parsing required.

10. Archival & web-monitoring sources
  - Common Crawl, Wayback snapshots for provenance and detecting removed/changed claims.

Suggested crawl cadence (MVP defaults):
- IR pages, press releases, sustainability pages: daily
- Regulatory filings & EDGAR/Companies House: daily/near-real-time
- Major news & trade press: daily (RSS/API)
- NGO reports/standards bodies: weekly to monthly
- Social media for prioritized accounts: hourly (or daily summaries)

Provenance & quality guidance
- Always store raw object, fetch timestamp, URL, HTTP headers, page snapshot, and parser/OCR confidence.
- Compute an evidence-quality score that weights source type and parse confidence; require corroboration from multiple high-quality sources before auto-verifying claims.

Entity discovery & onboarding
- Use the chat-based onboarding flow to seed competitor lists (company name + seed domain). Provide a CSV template for bulk onboarding.

See also: `docs/claim_examples.md` for concrete claim-type examples, extraction guidance, and JSON-shaped samples that the extractor and UI will use.


## Data model (high-level)
- Company
  - metadata: name, domain, industry, region
- SourceDocument
  - url / file, fetchTimestamp, rawText, parsedText, pdf metadata
- ExtractedClaim
  - type (commitment/target/metric), textual claim, normalized metric/date, confidence, provenance (document id + offset)
- Alert / Finding
  - claim references, status (new/verified/rejected), assigned reviewer, timestamps
- AuditLog
  - who/what/when for any action performed by the agent or user

## Agent behavior & autonomy levels
- Scheduled monitoring job (agent) fetches and ingests new documents.
  - Scan cadence is configurable: scheduled monitoring jobs run at frequencies set per-competitor or per-source group (user-configurable via UI or chat onboarding).
- Agent proposes extracted claims (automatic extraction + confidence score).
- Claims enter a "pending" queue for analyst verification (MVP: auto-suggest only; later: configurable thresholds for auto-verify).
- Human approval required for any external communication or for tagging a claim as "verified" in organization view.

## Models & architecture choices (MVP)
- Use an LLM provider (OpenAI or configurable) for extraction, classification, and natural-language summarization.
- Use Retrieval-Augmented Generation (RAG) with a vector DB (e.g., Milvus, Pinecone, or FAISS) to supply evidence to the model.
- Use smaller, cost-efficient models for routine parsing where appropriate, larger models for summarization and complex extraction.

## Integrations & infra
- Secrets: use OS secret store / cloud secret manager for API keys (do not store in repo).
- Storage: Postgres (structured metadata), vector DB for embeddings, object store for raw documents.
- Deployment: containerized services (Docker) deployable to cloud or k8s.
 
## Security & compliance
- Do not ingest private or paywalled content unless explicit permissions exist.
- Store only public evidence for competitors; redact any scraped PII by default.
- Audit trail for all agent actions; RBAC for who can approve findings or configure targets.

## Authentication & access control
- Account-based access: the system requires user accounts
- Modern auth flows: use OAuth 2.0 / OpenID Connect for web logins and issue short-lived JWT access tokens for API calls with secure refresh token handling.

## Success metrics & acceptance criteria
- Coverage: ability to track and index public sustainability reports for X competitors (configurable list)
- Timeliness: detect new report/publication within 48 hours of publication for prioritized sources
- Precision: extracted claims have >80% precision on a small validation set (MVP target)
- Usability: analyst can verify or reject a claim in under 3 minutes on average

## Example user stories
- As a Sustainability Manager, I can see all competitors' active commitments and their evidence so I can report on market positioning.
  - Acceptance: company detail page lists claims with direct evidence links and extraction confidence.
- As an Analyst, I can ask "Which competitors committed to net-zero by 2050?" and get a concise, sourced list.
  - Acceptance: query returns list with citations from documents.
- As an Admin, I can add a competitor domain to track and configure scraping cadence.
  - Acceptance: system starts ingesting new documents for that domain within scheduled jobs.

## Data privacy & ethical guardrails
- Agent must flag ambiguous or low-confidence extractions for manual review.
- No automatic outbound communications by default.
- Add a reviewer override log that records why a claim was accepted/rejected.

## Edge cases to handle
- Ambiguous language ("working toward", "aim to") — normalize as "soft" commitments and surface confidence.
- Multiple contradictory statements across sources (older vs. newer statements) — show timeline and provenance.
- Scanned PDFs and OCR errors — mark OCR confidence and surface raw page snippets.

## Minimal acceptance checklist (MVP)
- Ingestion pipeline stores raw docs and parsed text.
- Agent extracts claims and stores ExtractedClaim records with provenance and confidence.
- Simple web UI lists companies and retrievable evidence.
- Manual verification flow for claims.
 - Snapshot reports can be generated and downloaded (PDF or PPTX) containing an executive summary, list of key claims, and evidence citations; scheduled snapshots can be created for later review.

## Next steps (what I'll do after you confirm these are correct)
1. Produce `docs/technical-design.md` with architecture, component responsibilities, and API contracts.
2. Produce `docs/tasks.md` with sprint-sized tasks, estimates, and tests to implement MVP.
3. Start implementing the highest-priority coding task (scaffold backend + ingestion) once tasks are approved.
