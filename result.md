# Rakshak AI Test Results

This file is append-only. Each entry records the scope, command, counts, failures, fixes and remaining issues.

## 2026-12-22 — Phase 0 initialization

- **Module:** Foundations and documentation
- **Test command:** Repository inspection and documentation consistency review; no application test suite exists yet.
- **Passed:** 1 review
- **Failed:** 0
- **Failures and causes:** None.
- **Fixes applied:** Created the required project documentation, reconciled the Python-only MVP constraint with the Java suggestion, and prepared the minimal directory layout.
- **Remaining issues:** `rakshak_v3_architecture.png` is referenced by AGENTS.md but absent. No runtime application or automated test suite exists by design.
- **Regression results:** Not applicable; no prior implementation exists.

### Verification follow-up

- Required documentation and planned directories exist and are non-empty where documentation is required.
- Cross-document checks passed for the Python/FastAPI decision, Phase 1 as the exact next task, specialist abstention/error semantics and emergency guidance.
- No runtime implementation, dependency manifest or placeholder AI model was created.
- Git status could not be inspected because the environment reports an invalid macOS Command Line Tools path (`xcrun` unavailable); this is an environment limitation, not a repository finding.

## 2026-12-22 — Phase 1 backend foundations

- **Module:** Backend skeleton and configuration
- **Python:** 3.14.7 in `/Users/rudraprasaddash/Rakshak-AI/.venv`; declared support `>=3.11,<3.15`.
- **Dependencies installed:** `fastapi>=0.115,<1.0`, `pydantic-settings>=2.6,<3.0`, `uvicorn[standard]>=0.34,<1.0`, `httpx>=0.27,<1.0`, `pytest>=8.3,<9.0`.
- **Test command:** `'/Users/rudraprasaddash/Rakshak-AI/.venv/bin/python' -m pytest` from `backend/`.
- **Passed:** 7
- **Failed:** 0
- **Failures and causes:** Initial collection failed due to a test-name syntax typo and package import path configuration. Both were corrected before the passing run.
- **Fixes applied:** Added backend package marker, corrected pytest import path and test name, then reran the full suite.
- **Remaining issues:** FastAPI/Starlette emitted one `TestClient` deprecation warning recommending `httpx2`; no test failed. CI matrix and deployment configuration remain for later work.
- **Regression results:** All Phase 1 tests passed: application startup, health response, configuration defaults, environment overrides, invalid settings, expected exception handling and unexpected-error sanitization.

## 2026-12-22 — Python 3.12 environment standardization

- **Module:** Project runtime environment
- **Python availability:** Python 3.12.16 found at `/opt/homebrew/bin/python3.12`.
- **Fresh environment:** Created `/Users/rudraprasaddash/Rakshak-AI/.venv312` with Python 3.12. The existing `.venv` Python 3.14 environment was not reused or deleted.
- **Dependency installation:** `'/Users/rudraprasaddash/Rakshak-AI/.venv312/bin/python' -m pip install -e 'backend[test]'` completed successfully from `backend/pyproject.toml`.
- **Installed direct dependencies:** FastAPI 0.168.4, Pydantic Settings 2.16.4, Uvicorn 0.58.0, HTTPX 0.29.0 and pytest 8.4.2, with their declared transitive dependencies.
- **Test command:** `'/Users/rudraprasaddash/Rakshak-AI/.venv312/bin/python' -m pytest` from `backend/`.
- **Passed:** 7
- **Failed:** 0
- **Failures and causes:** None.
- **Migration status:** Successful. `backend/pyproject.toml` now requires `>=3.12,<3.13`; documentation and task tracking were updated. The old `.venv` remains temporarily because the migration safety rule requires retaining it until verification is complete.
- **Warnings:** One existing FastAPI/Starlette `TestClient` deprecation warning recommending `httpx2`; no test failure.

## 2026-12-22 — Phase 3 hardening

- **Module:** Evidence extraction hardening
- **Python:** 3.12.16 in `/Users/rudraprasaddash/Rakshak-AI/.venv312`.
- **Test-first command:** `../.venv312/bin/python -m pytest tests/test_extraction.py -q` from `backend/`.
- **Initial failing result:** 13 failures. The failures exposed missing cross-segment pending context, password forms without a separator, card/CVV/expiry rules, unknown UPI suffix handling and concurrent duplicate error normalization.
- **Fixes applied:** Added non-secret pending rule state across contiguous segments, multilingual/contextual redaction, payment-card/CVV/expiry rules, generic syntactically bounded UPI provider matching, and atomic duplicate-insert mapping to `DUPLICATE_SEGMENT`.
- **Final test command:** `../.venv312/bin/python -m pytest -q` from `backend/`.
- **Passed:** 63
- **Failed:** 0
- **Regression results:** All prior Phase 1, Phase 2 and Phase 3 tests pass. One existing Starlette `TestClient` deprecation warning remains; no test failed.
- **Persistence status:** Only redacted text, sequence/language/source metadata, derived entities and a non-secret pending rule name are persisted in `evidence.metadata`. Raw input values are not persisted, logged or returned. No `0002` migration is needed because the existing deterministic evidence identifier primary key rejects the concurrent duplicate atomically.
- **Remaining redaction gaps:** Numbers spoken as words, obfuscated or misspelled sensitive keywords, unusual separators/Unicode homoglyphs, values split across more than one following segment, and sensitive values not preceded by a supported keyword may not match. Generic UPI syntax cannot verify that a provider exists; rule matches are not identity or fraud verification. When uncertain, future rules should prefer redaction over retention.
- This entry supersedes the earlier Phase 3 gap list for password separators and unsupported UPI suffixes: those two hardening cases are now covered by tests and implementation.

## 2026-12-22 — Phase 2 incident and session management

- **Module:** Incident Intelligence foundation
- **Implementation:** SQLAlchemy 2.x models, repository/service layer, incident/session/evidence REST endpoints, optimistic concurrency, state transition validation and Alembic baseline migration.
- **Database:** SQLite used for isolated tests and local default; models and engine configuration are PostgreSQL-compatible. No Redis, Neo4j, authentication, file storage or media processing added.
- **Test command:** `'/Users/rudraprasaddash/Rakshak-AI/.venv312/bin/python' -m pytest` from `backend/`.
- **Passed:** 16
- **Failed:** 0
- **Failures and causes:** None.
- **Coverage of requirements:** Incident creation/retrieval/update/closure, history, session lifecycle, evidence registration and association, missing resources, duplicate/invalid identifiers, invalid transitions, stale-version conflicts and cross-instance SQLite persistence.
- **Migration:** Alembic `0001_create_incident_schema` upgrade verified on SQLite.
- **Warnings:** One existing FastAPI/Starlette `TestClient` deprecation warning recommending `httpx2`; no test failure.
- **Remaining limitations:** Authentication, user authorization, consent records, raw evidence storage, evidence processing, audit history and external PostgreSQL execution remain deferred.

## 2026-12-22 — Phase 3 evidence extraction

- **Module:** Evidence extraction
- **Test command:** `'/Users/rudraprasaddash/Rakshak-AI/.venv312/bin/python' -m pytest` from `backend/`.
- **Passed:** 48
- **Failed:** 0
- **Regression:** The original 16 Phase 1/2 tests remain passing; 32 Phase 3 tests cover multilingual redaction, entity extraction, sequence handling, privacy leakage and persistence.
- **Implemented:** Pure extraction contracts/service, English/Hindi/Odia and romanized/code-mixed keyword rules, deterministic redaction, phone/UPI/URL/money extraction, redacted segment endpoint and sanitized FastAPI validation errors.
- **Persistence:** Only `redacted_text`, segment metadata and derived entities are persisted in the existing `evidence.metadata` JSON column. Raw input is not persisted, logged or returned. No `0002` migration is needed; `0001_create_incident_schema` remains unchanged.
- **SQLite path verification:** The previous relative default could differ by working directory. The default is now an absolute repository-root path; configuration tests verify CWD independence and Alembic upgrade from `backend/` was verified.
- **Known redaction gaps:** Numbers spoken as words, obfuscated or misspelled keywords, unsupported UPI provider suffixes, passwords without an explicit separator, and unusual formatting outside the deterministic patterns may not be caught. Rule matches are not identity or fraud verification.
- **Warnings:** One existing FastAPI/Starlette `TestClient` deprecation warning recommending `httpx2`; no test failure.
