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


## DI-02 · 2026-12-19 · Trace an upload to source passages

**Goal.** Follow a synthetic SAP provisioning ticket from upload through storage and supervised design testing. Open APD-01-SAP → Documents. Upload examples/APD-01-Approval.txt as Design / walkthrough. The Storage & source map receipt verifies the original file against its SHA-256 and shows the relative key, database ID and available passages. Reopen it from the file card after restart. The receipt lists available passages, not proof that a model reviewed them all.

**Implementation.** New PDF and workbook extracts record section offsets. The Python window generator respects those offsets, prefers line endings and preserves overlap. Locations use 1-based extracted-text character positions. Workbook row markers describe the range in the retained passage. A source digest, bounds and content determine the passage ID. The supervised design path records the matching window and digest for verified quotes and includes them in workpaper citations. Earlier extracts may rely on inferred page or sheet markers. Repeated quotes can match multiple windows. The locator records the first matching window, not an exact cell reference.

**Storage.** The local demo launcher starts in the extracted project directory, forces offline mock mode and uses demo-data/storage plus demo-data/controllens.db. For a normal source run, defaults are storage and controllens.db under the backend working directory. Docker Compose mounts the evidence volume at /data/storage and PostgreSQL uses pgdata. Removing evidence is a soft delete. Keep uploads out of Git. Use disposable, synthetic records with the demo credentials.

**Local verification.** 29 backend tests passed. New cases cover authenticated access, stable IDs, original file checksums, reconstructing text spans and worksheet boundaries. TypeScript passed. No paid provider required.

**Next.** Evaluate retrieval against a labeled evidence set. Current limits include text truncation, no local OCR, approximate worksheet windows and no cell-level lineage.

**Restart check.** Browser upload of examples/APD-01-Approval.txt on a fresh local database produced E5 and 793 stored characters. After restarting the server, the receipt reopened with the same ID and SHA-256. A byte comparison with the source passed. Windows launcher remains untested on Windows.
