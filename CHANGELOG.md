# Changelog

All notable changes are recorded here. The project has not reached a release.

## Unreleased — 2026-12-22

- Implemented Phase 3 evidence extraction with multilingual deterministic redaction, conservative entity extraction and explicit segment ordering.
- Hardened Phase 3 with cross-segment keyword context, password/card/CVV/expiry redaction, unknown UPI suffix extraction and concurrent duplicate normalization.
- Added privacy-safe validation errors and a redacted-only segment endpoint using the existing evidence metadata column; no `0002` migration was required.
- Fixed the default SQLite path to be CWD-independent for Alembic and Uvicorn.
- Implemented Phase 2 incident/session management with SQLAlchemy models, repository/service boundaries, REST endpoints and Alembic baseline migration.
- Added incident status transition validation, evidence metadata registration and optimistic version conflict handling.
- Added 9 Phase 2 integration tests; the complete backend suite passes with 16 tests.
- Implemented Phase 1 backend foundations: FastAPI application factory, typed settings, JSON logging, central exception handlers and `GET /health`.
- Added backend `pyproject.toml`, `.env.example`, pytest configuration and seven backend tests.
- Standardized the required Python runtime to `>=3.12,<3.13` and verified the backend on Python 3.12.16 in a fresh `.venv312` environment.
- Initialized project specification, roadmap, task register and architecture decisions.
- Added initial REST, WebSocket, incident and specialist contracts.
- Added security and privacy requirements covering consent, redaction, SSRF and prompt injection.
- Prepared the minimal backend/frontend module layout without runtime implementation or dependencies.
- Documented the Python/FastAPI modular monolith decision for the MVP.
