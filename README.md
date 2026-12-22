# Rakshak AI

Rakshak AI is a web-first digital financial safety companion that detects evolving social-engineering behaviour and guides citizens before financial loss.

## Current status

**Phase 3 — Evidence extraction is complete and hardened.** The repository contains a pure text/transcript extraction service with multilingual deterministic redaction, cross-segment sensitive-keyword context, conservative entity extraction, privacy-safe validation errors, concurrency protection and redacted-only persistence. Audio, OCR, AI and external services have not been added.

## Repository guide

- [PROJECT_SPEC.md](./PROJECT_SPEC.md) — requirements, architecture, modules and phase gates
- [ROADMAP.md](./ROADMAP.md) — current status and exact next task
- [TASKS.md](./TASKS.md) — actionable work and verification status
- [DECISIONS.md](./DECISIONS.md) — architectural decisions and resolved conflicts
- [API_CONTRACTS.md](./API_CONTRACTS.md) — initial API, WebSocket and model contracts
- [SECURITY_PRIVACY.md](./SECURITY_PRIVACY.md) — safety, privacy and security controls
- [result.md](./result.md) — append-only test history
- [CHANGELOG.md](./CHANGELOG.md) — implementation changes
- [AGENTS.md](./AGENTS.md) — governing project and agent instructions

## Backend setup

The backend requires Python `>=3.12,<3.13`. The migration was verified with Python 3.12.16 in the fresh `.venv312` environment.

From the repository root:

```bash
cd backend
../.venv312/bin/python -m pytest
cd ..
.venv312/bin/uvicorn backend.app.main:app --reload
```

When `RAKSHAK_DATABASE_URL` is unset, the local SQLite database resolves to `rakshak.db` at the repository root, independent of whether Alembic runs from `backend/` or Uvicorn runs from the repository root. The schema can be created or upgraded with:

```bash
cd backend
../.venv312/bin/alembic upgrade head
```

Set `RAKSHAK_DATABASE_URL` to a PostgreSQL-compatible SQLAlchemy URL for deployment. Phase 3 does not install a PostgreSQL driver or connect to external databases.

The health check is available at `GET http://127.0.0.1:8000/health` and returns:

```json
{"status":"ok","service":"Rakshak AI","environment":"development"}
```

Configuration is loaded from `RAKSHAK_*` environment variables. Copy [backend/.env.example](./backend/.env.example) to a local `.env` only when needed; do not commit secrets.

## Planned layout

```text
backend/
  app/          # Python/FastAPI modular monolith modules
  tests/        # Backend unit and integration tests
frontend/
  src/          # React/TypeScript application
docs/           # Supporting design material when added
```

Runtime modules and dependencies will continue to be introduced phase by phase. The next phase is behavioural threat detection over redacted extraction output.

## Safety boundary

Rakshak does not record cellular calls, move money, request OTPs/PINs/passwords or automatically file complaints. If money has already been sent, the emergency path must direct the user to call 1930 and their bank immediately.
