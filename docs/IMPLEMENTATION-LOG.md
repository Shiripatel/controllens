# ControlLens implementation log

Scope is ITGC testing with local development and synthetic evidence. Append dated entries with affected workflow, verification, limitations and decisions. Use Git history for exact revisions.

| Step | Capability | Status and acceptance target |
|---|---|---|
| 1 | Ingestion and preprocessing | Initial coverage reporting shipped. See DI-01. |
| 2 | Structure and source locations | Existing overlapping windows. Next preserve page, sheet, row and source hash through retrieval and workpaper export. |
| 3 | Embeddings | Planned. Compare locally hosted models against the keyword baseline on approved synthetic cases. |
| 4 | Hybrid retrieval | Planned. Measure retrieved evidence coverage and false matches. Enforce engagement and control scope before search. |
| 5 | Evidence mapping | Existing supervised D&I path. Extend to procedure-level mapping, conflicts and explicit evidence gaps. |
| 6 | Workflow persistence | Planned. Test restart and approval recovery before choosing orchestration infrastructure. |
| 7 | D&I execution | Existing runner. Close approval gaps in bulk and API paths and verify reviewer independence. |
| 8 | Evaluation | Start fixtures now. Require known answers, unsupported claims and reviewer corrections in regression testing before live use. |

## DI-01 · 2026-12-19 · Extraction coverage

**Decision.** Parse originals in Python. Separate what the parser extracted, what was retained as search text and what was supplied to a model. No new AI service, API key or paid infrastructure needed. Existing configured intake behavior remains in place.

**Change.** Migration 0004 adds nullable evidence metadata. New uploads and fresh demo files report text, partial, visual, empty or failed status. Track PDF page text counts, workbook sheet counts and row markers, Word body paragraphs and CSV nonblank data rows. Documents exposes warnings and the design preview carries them forward. Sampling rechecks the source hash and rejects malformed tables. Re-check runs intake only. Existing records retain their original text and have no backfilled coverage.

**Local acceptance.** Run python -m pytest -q from backend. 27 passed on SQLite, including ingestion, workflow and journal tests. TypeScript compilation passed. Local Chromium upload of a synthetic 21,000-row CSV showed 303,899 source characters, 200,000 retained and all 21,000 nonblank rows in the profile. Duplicate headers returned 422 before sampling. The late-file retrieval test remains in the suite.

**Limits.** Counts include extracted formatting markers where applicable. PDF pages under 20 characters are flagged heuristically. No local OCR. Excel uses cached cell values and the active sheet for sampling, with row 1 as headers. Embedded objects, macro logic and formula recalculation are outside scope. Character caps remain 200,000 for retained text and 20,000 for live text intake. The model may receive a smaller subset. A successful parse never establishes source completeness or audit sufficiency. PostgreSQL and live provider testing remain open.

**Inputs for the next step.** Continue with synthetic SAP access policies, walkthroughs, tickets and grant exports. For organization-specific validation, obtain sanitized examples, approved testing criteria and expected exceptions. Decide permission for external document processing before any live provider evaluation. Keep credentials out of Git and chat.
