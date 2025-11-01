# Claim examples and extraction guidance

This document contains concrete examples for each recommended `claim_type`, suggested normalized fields, JSON-shaped extraction examples, and notes for verification and edge cases. Use these for labeling, QA, extractor prompt design, and UI display.

---

Summary of claim_type values
- commitment
- target
- metric
- policy
- initiative
- verification
- retraction
- ambiguous

For each example below: sample raw text → what to extract → normalized fields → JSON-like ExtractedClaim → verification notes.

---

1) commitment

- Raw:
  "We are committed to achieving net-zero greenhouse gas emissions."

- What to extract:
  canonical claim text, whether language is soft/hard, any timebound language

- Normalized fields:
  claim_type = commitment
  commitment_level = soft | firm
  normalized_value = null
  target_date = null

- JSON example:
  {
    "claim_type": "commitment",
    "claim_text": "We are committed to achieving net-zero greenhouse gas emissions.",
    "normalized_value": null,
    "confidence": 0.87,
    "provenance": [{"doc_id":"d1","offset":123}],
    "status": "pending"
  }

- Verification notes:
  Flag for follow-up: check if there are backing targets/metrics. Mark soft language when words like "committed to", "aim to", "working toward" appear.

---

2) target

- Raw:
  "We will reduce scope 1 and 2 emissions by 50% by 2030 (baseline 2019)."

- What to extract:
  numeric goal, baseline, scope, date

- Normalized fields:
  claim_type = target
  normalized_value = { "type":"percent", "value":50, "unit":"%" }
  target_date = "2030-01-01" (ISO)
  baseline_year = 2019
  scope = ["scope 1","scope 2"]

- JSON example:
  {
    "claim_type":"target",
    "claim_text":"Reduce scope 1 and 2 emissions by 50% by 2030 (baseline 2019).",
    "normalized_value": {"type":"percent","value":50,"unit":"%"},
    "target_date":"2030-01-01",
    "scope":["scope 1","scope 2"],
    "confidence":0.95,
    "provenance":[{"doc_id":"d2","offset":456}],
    "status":"pending"
  }

- Verification notes:
  Check for baseline and methodology; prefer numeric targets in official reports.

---

3) metric

- Raw:
  "Our CO2 emissions were 1.2 million tonnes in 2024, down 12% year-over-year."

- What to extract:
  observed numeric values and the period

- Normalized fields:
  claim_type = metric
  normalized_value = {"type":"count","value":1200000,"unit":"tCO2"}
  period = "2024"
  delta = {"type":"percent","value":-12}

- JSON example:
  {
    "claim_type":"metric",
    "claim_text":"CO2 emissions were 1.2 million tonnes in 2024, down 12% YoY.",
    "normalized_value":{"type":"count","value":1200000,"unit":"tCO2"},
    "period":"2024",
    "confidence":0.92,
    "provenance":[{"doc_id":"d3","offset":10}],
    "status":"verified"
  }

- Verification notes:
  Parse magnitude words ("million"), convert to canonical units, and check for unit ambiguity.

---

4) policy

- Raw:
  "We will no longer purchase coal-derived electricity after 2026 in all our operations."

- What to extract:
  scope, effective date, required action

- Normalized fields:
  claim_type = policy
  policy_scope = "operations" (or region-specific)
  effective_date = "2026-01-01"

- JSON example:
  {
    "claim_type":"policy",
    "claim_text":"We will no longer purchase coal-derived electricity after 2026.",
    "policy_scope":"operations",
    "effective_date":"2026-01-01",
    "confidence":0.88,
    "provenance":[{"doc_id":"d4","offset":200}],
    "status":"pending"
  }

- Verification notes:
  Detect if policy is global vs regional and whether exceptions are specified.

---

5) initiative

- Raw:
  "Launching a supplier decarbonization program to reduce Scope 3 emissions across our top 200 suppliers."

- What to extract:
  initiative name (if present), scope, intended outcomes

- Normalized fields:
  claim_type = initiative
  initiative_name = "Supplier Decarbonization Program"
  scope_companies = "top 200 suppliers"

- JSON example:
  {
    "claim_type":"initiative",
    "claim_text":"Launching a supplier decarbonization program for top 200 suppliers.",
    "initiative_name":"Supplier Decarbonization Program",
    "scope":"top 200 suppliers",
    "confidence":0.78,
    "provenance":[{"doc_id":"d5","offset":78}],
    "status":"pending"
  }

- Verification notes:
  Initiatives may lack numeric targets; mark as supportive evidence for broader commitments.

---

6) verification (third-party assurance)

- Raw:
  "Our 2023 greenhouse gas inventory was assured by an independent third party (Level AAA)."

- What to extract:
  assurance body, scope, level, date

- Normalized fields:
  claim_type = verification
  verifier_name, assurance_level, verified_period

- JSON example:
  {
    "claim_type":"verification",
    "claim_text":"2023 GHG inventory assured by independent third party (Level AAA).",
    "verifier_name":"ThirdParty Ltd",
    "assurance_level":"AAA",
    "period":"2023",
    "confidence":0.9,
    "provenance":[{"doc_id":"d6","offset":22}],
    "status":"verified"
  }

- Verification notes:
  Prefer named verifiers and links to audit statements; treat these as high-trust evidence.

---

7) retraction / change

- Raw:
  "We are revising our 2030 target to reflect new baselines; previous commitment to 40% reduction has been withdrawn."

- What to extract:
  previous claim reference, new claim text, retraction flag, effective date

- Normalized fields:
  claim_type = retraction (or change)
  previous_claim_ref, new_claim_text, effective_date

- JSON example:
  {
    "claim_type":"retraction",
    "claim_text":"Previous commitment to 40% reduction withdrawn; revising 2030 target.",
    "previous_claim_ref":"claim-uuid-123",
    "effective_date":"2025-10-01",
    "confidence":0.9,
    "provenance":[{"doc_id":"d7","offset":12}],
    "status":"pending"
  }

- Verification notes:
  Treat retractions as high-priority alerts for analysts.

---

8) ambiguous / soft language

- Raw:
  "We are exploring options to cut emissions and will consider setting formal targets."

- What to extract:
  mark as ambiguous/soft; no numeric normalization

- Normalized fields:
  claim_type = ambiguous
  intensity = low
  action_recommended = "manual review"

- JSON example:
  {
    "claim_type":"ambiguous",
    "claim_text":"We are exploring options to cut emissions.",
    "confidence":0.45,
    "provenance":[{"doc_id":"d8","offset":5}],
    "status":"pending"
  }

- Verification notes:
  Require human annotation; do not auto-verify.

---

Heuristics & extraction rules (practical)
- Number + unit (%, tonnes, GWh, tCO2) → candidate metric.
- Number + "by" + date → target.
- Verbs like "commit", "pledge", "intend", "aim" without numeric → commitment (soft/hard classification).
- Phrases like "assured by", "verified by" → verification.
- "policy", "will no longer", "ban", "require" → policy.
- "launch", "program", "project", "pilot" → initiative.
- Negation or "withdraw", "revised", "retract" → retraction/change.

Normalization rules
- Dates: ISO (YYYY-MM-DD). If only year provided use YYYY-01-01 and mark day/month inferred.
- Percentages: store numeric value and unit "%".
- Quantities: convert to canonical units (e.g., tCO2e); parse magnitude words (million, billion).
- Scope: canonical tags ["scope 1","scope 2","scope 3","global","region:EU"].

Confidence scoring suggestions
- Base score on: source type weight (official > regulatory > third-party > news > social), numeric clarity, OCR/parse confidence, LLM extraction score, cross-source corroboration.
- Example thresholds:
  - >0.85: auto-suggest (still pending until analyst verifies)
  - 0.5–0.85: flag for review
  - <0.5: store as low-confidence / ambiguous

Edge cases & handling
- Contradictory claims: show timeline and provenance; do not auto-verify; alert analysts.
- Implied commitments: label ambiguous.
- Conditional targets: capture condition and lower confidence.
- Tables: parse table cells as separate evidence chunks with cell coordinates in provenance.
- Non-English: store original and translated text; track translation confidence.

UI / UX labeling guidance
- Display claim_type, normalized fields (value/date/scope), provenance links, and confidence.
- Quick actions: Verify, Reject, Add note, Link to original document, Create alert, Add to report.
- Show extraction reasons: e.g., "extracted from PDF page 7; OCR confidence 0.78; source: company IR page".

---

Next steps (suggested)
- Use these examples to create a small labeled dataset (I can generate 30–100 example sentences across types).
- Add a test harness that validates extractor output against the JSON schema.

If you want, I can now generate a labeled dataset (CSV/JSONL) of example sentences across claim types for training and tests.
