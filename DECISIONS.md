# Rakshak AI Architecture Decisions

## D-001 — Use Python/FastAPI for the MVP core

- **Date:** 2026-12-22
- **Decision:** Use Python with FastAPI as the primary backend and a modular monolith initially. Do not introduce Java in the MVP.
- **Conflict resolved:** AGENTS.md lists Java/Spring Boot for gateway, incident, orchestrator, graph and risk as a suggested stack, while the task explicitly prohibits Java in the MVP and names Python/FastAPI as the primary backend.
- **Alternatives:** Follow the Java suggestion immediately; split into microservices; use another Python web framework.
- **Reason:** The explicit task constraint is authoritative, and a modular monolith reduces operational coupling while the product contracts and safety policies are still evolving.
- **Consequences:** Domain modules must have clear Python interfaces so a later service extraction remains possible. Java is out of scope unless a future decision explicitly revises the MVP constraint.

## D-002 — Treat the text pipeline as authoritative until the diagram is supplied

- **Date:** 2026-12-22
- **Decision:** Use the pipeline in AGENTS.md and PROJECT_SPEC.md as the current architecture reference.
- **Context:** AGENTS.md references `rakshak_v3_architecture.png`, but repository inspection found no such file or other architecture diagram.
- **Reason:** Work can proceed without inventing undocumented components; a supplied diagram will require an explicit reconciliation review.
- **Consequences:** Diagram alignment remains an open documentation task, not an implementation blocker for Phase 1.

## D-003 — Build in gated phases

- **Date:** 2026-12-22
- **Decision:** Implement one phase/module at a time, with contracts, tests and documentation updates required before advancing.
- **Reason:** This matches the requested incremental development philosophy and limits unverified safety behaviour.
- **Consequences:** No application code or dependencies are added during Phase 0.

## D-004 — Standardize the project runtime on Python 3.12

- **Date:** 2026-12-22
- **Decision:** Set the backend requirement to `>=3.12,<3.13` and validate Phase 1 in a fresh Python 3.12.16 virtual environment.
- **Reason:** A single Python 3.12 runtime reduces local and CI variability while remaining compatible with the current FastAPI/Pydantic stack.
- **Consequences:** The superseded environment is no longer the project runtime and is retained only until migration verification is complete. Dependencies remain limited to FastAPI, Pydantic Settings, Uvicorn and pytest/httpx for this phase.

## D-005 — Persist redacted segment metadata in the existing evidence JSON column

- **Date:** 2026-12-22
- **Decision:** Store a segment’s redacted text, sequence, language, source type and derived entities in the existing `evidence.metadata` JSON column. Never store raw segment text.
- **Alternatives:** Add a dedicated segment table/migration; persist raw text for later processing; keep extraction results only in memory.
- **Reason:** Phase 3 requires a validated extraction boundary and evidence references. The existing JSON metadata column is sufficient, avoids a schema change, and allows Phase 4 to consume redacted output.
- **Consequences:** No `0002` Alembic migration is needed. A dedicated table may be considered later if query volume or audit requirements justify it.

## D-006 — Resolve SQLite paths from the repository location

- **Date:** 2026-12-22
- **Decision:** The default SQLite URL is an absolute path derived from `backend/app/core/config.py`, so Alembic from `backend/` and Uvicorn from the repository root use the same database file.
- **Reason:** The prior relative `sqlite:///./rakshak.db` default could create different files by working directory.
- **Verification:** The configuration test asserts CWD-independent URLs, and Alembic upgrade was run from `backend/` against the canonical configuration.

## D-007 — Use the existing evidence identifier as the segment uniqueness boundary

- **Date:** 2026-12-22
- **Decision:** Do not add an Alembic `0002` migration for segment sequencing. The deterministic evidence identifier already serves as a primary key for the `(incident_id, session_id, segment_sequence)` identity; a race at insertion is translated to `DUPLICATE_SEGMENT`.
- **Alternatives:** Add a dedicated unique constraint or segment table; allow the second write to overwrite; rely only on a pre-insert read.
- **Reason:** The existing primary key rejects the concurrent duplicate atomically, and the forced two-client test verifies one winner and one conflict without changing the schema.
- **Consequences:** The database preserves uniqueness, but a future schema redesign must retain an equivalent atomic constraint.
