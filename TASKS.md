# Rakshak AI Tasks

Statuses: `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`. A task is `DONE` only after its stated verification passes.

## Phase 0 — Foundations

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| P0-01 | Inspect repository, AGENTS.md and architecture assets | DONE | None | Inspection recorded in result.md |
| P0-02 | Resolve Java suggestion versus Python-only MVP | DONE | P0-01 | Decision D-001 recorded |
| P0-03 | Define project scope, module boundaries and phases | DONE | P0-01 | PROJECT_SPEC.md reviewed |
| P0-04 | Define initial API and specialist contracts | DONE | P0-03 | API_CONTRACTS.md reviewed |
| P0-05 | Define security and privacy requirements | DONE | P0-03 | SECURITY_PRIVACY.md reviewed |
| P0-06 | Prepare minimal folder structure | DONE | P0-03 | Directories exist; no runtime files added |
| P0-07 | Cross-check documentation consistency | DONE | P0-02–P0-06 | Documentation consistency checks completed |

## Phase 1 — Backend skeleton and configuration

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| P1-01 | Select and document the supported Python version | DONE | P0 complete | Python 3.12.16 environment verified; D-004 recorded |
| P1-02 | Add minimal backend dependency manifest | DONE | P1-01 | `backend/pyproject.toml` and isolated installation |
| P1-03 | Implement typed configuration with safe defaults | DONE | P1-02 | Configuration tests for defaults, overrides and invalid values |
| P1-04 | Implement FastAPI app factory and health endpoint | DONE | P1-03 | Application and endpoint tests |
| P1-05 | Add structured logging and central exception handling | DONE | P1-04 | Expected and unexpected error tests |
| P1-06 | Configure and run pytest | DONE | P1-04 | 7 tests passed |

## Phase 2 — Incident and session management

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| P2-01 | Define versioned incident state models | DONE | All Phase 1 tasks | Pydantic schemas and SQLAlchemy models tested |
| P2-02 | Define session lifecycle and consent boundary | DONE | P2-01 | Session lifecycle and association tests |
| P2-03 | Define persistence interface without selecting a database integration | DONE | P2-01 | SQLAlchemy repository and SQLite persistence tests |
| P2-04 | Implement incident/session/evidence REST endpoints | DONE | P2-01–P2-03 | 16 backend tests passed |
| P2-05 | Add Alembic baseline migration | DONE | P2-03 | Migration upgrade verified on SQLite |

## Phase 3 — Evidence extraction

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| P3-01 | Define redacted text/transcript input contract | DONE | All Phase 2 tasks | Contract and validation tests |
| P3-02 | Implement extraction boundary without media processing | DONE | P3-01 | Pure service and API tests |
| P3-03 | Implement multilingual deterministic redaction | DONE | P3-01 | 24 synthetic sensitive-value cases pass |
| P3-04 | Extract conservative entities with redacted offsets | DONE | P3-02 | Phone, UPI, URL and money tests pass |
| P3-05 | Enforce sequence ordering and privacy-safe errors | DONE | P3-02 | Duplicate/out-of-order and validation leak tests pass |
| P3-06 | Verify persistence path and migration requirement | DONE | P3-02 | Alembic from 0001 passes; no 0002 needed |
| P3-07 | Harden cross-segment sensitive keyword context | DONE | P3-03, P3-05 | English, Hindi and Odia keyword/value tests plus API persistence test pass |
| P3-08 | Add password, card, CVV and expiry redaction rules | DONE | P3-03 | Synthetic separator and multilingual payment-card tests pass |
| P3-09 | Accept unknown syntactically valid UPI provider suffixes | DONE | P3-04 | Unknown suffix entity test passes; URL/email boundary remains protected |
| P3-10 | Normalize concurrent duplicate segment writes | DONE | P3-05, P3-06 | Forced concurrent request test yields one 201 and one `409 DUPLICATE_SEGMENT` |

## Phase 4 — Behavioural threat detection

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| P4-01 | Define behavioural signal contract over redacted extraction output | TODO | All Phase 3 tasks | Contract review and synthetic tests |

## Environment standardization

| ID | Task | Status | Dependencies | Verification |
| --- | --- | --- | --- | --- |
| ENV-01 | Check Python 3.12 availability | DONE | Phase 1 complete | `/opt/homebrew/bin/python3.12` version 3.12.16 found |
| ENV-02 | Create a fresh Python 3.12 virtual environment | DONE | ENV-01 | `.venv312` created independently of `.venv` |
| ENV-03 | Install backend dependencies from `pyproject.toml` | DONE | ENV-02 | Editable backend install completed |
| ENV-04 | Run backend regression suite on Python 3.12 | DONE | ENV-03 | 7 tests passed |
| ENV-05 | Retire the superseded Python environment | TODO | ENV-04 | Deferred; previous environment retained per migration safety rule |

## Phase gates

- Do not start Phase 2 until all Phase 1 tasks are `DONE` or a documented blocker is approved.
- Every phase must update contracts and documentation when interfaces change.
- Every phase must append test evidence to [result.md](./result.md).
