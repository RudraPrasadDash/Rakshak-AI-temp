# Rakshak AI — Project Specification

## 1. Purpose

Rakshak AI is a web-first, real-time digital financial safety companion. It analyzes user-provided evidence and evolving conversational behaviour to warn citizens about social-engineering attacks before financial loss, while preserving user control and privacy.

The core research question is whether behaviour and attack sequence reveal risk early enough to intervene, independent of identity-based blacklists.

## 2. Scope

### MVP

1. Real-time scam copilot over explicitly user-provided audio or recorded audio.
2. Multilingual behavioural and sequence detection: English, Hindi and Odia first; Tamil and Telugu later.
3. SLM routing, retrieval-augmented guidance and configurable Gemini conversational replies.
4. Server-side Safe Link inspection.
5. QR and UPI analysis.
6. Incident state and report draft.
7. Living threat intelligence with provenance and explicit uncertainty.

### Stretch

Document and currency vision, desktop screen sharing, graph analytics and a dashboard.

### Research only

Reinforcement learning, continual learning, federated learning and emerging-threat prediction. Reinforcement learning must remain simulation-only.

### Non-goals

Rakshak will not record cellular calls, monitor other apps, move money, file complaints automatically or declare a person guilty. An ordinary Android app must not claim access to the audio stream of a call occurring on the same device; live demonstrations use a second device near the speaker or recorded audio.

## 3. Safety and privacy requirements

- If money was sent, show instructions to call 1930 and the user’s bank immediately without waiting for an AI service.
- The emergency path must work when models, retrieval and networks fail.
- Never request or retain OTPs, PINs or passwords. Redact them, Aadhaar, PAN and account numbers before logs or external APIs.
- Keep phone numbers and UPI IDs only when needed as incident evidence, with access control and retention rules.
- Advise ending suspicious calls. Suggested replies are short, non-confrontational and never intended to help a user argue or stall.
- Absence of findings is never a safety assertion; use `INSUFFICIENT_EVIDENCE`.
- A user report is not proof. `REPORTED` must not be labelled fraudulent by public lookup.
- Alerting, sharing or reporting requires confirmation or prior explicit opt-in.
- Uploaded, transcribed and fetched content is untrusted data, never model instructions.
- Explicit consent is required before capture. Raw audio and screen frames are deleted by default.

## 4. Architecture

The initial implementation is a modular monolith with a Python/FastAPI backend, a React/TypeScript frontend and independently testable domain modules. Application logic, model adapters and external integrations are kept separate. Asynchronous processing is used for streaming work and WebSockets for real-time updates.

```text
Input
  -> Evidence extraction and redaction
  -> Session manager and incident intelligence
  -> SLM router and orchestrator
  -> Parallel specialist modules
  -> Risk fusion and deterministic policy path
  -> KG-RAG and conversational assistant when appropriate
  -> Citizen protection and user-confirmed actions
  -> Threat intelligence
```

The referenced `rakshak_v3_architecture.png` was not present during initialization. This textual pipeline is the current source of truth until the diagram is supplied.

## 5. Technology choices

- Backend: Python 3.12, FastAPI, Pydantic, WebSockets, SQLAlchemy and Alembic.
- Frontend: React, TypeScript, Tailwind CSS, Web Audio API and desktop Screen Capture API.
- AI/ML: PyTorch, Transformers, Whisper or a suitable streaming ASR, OpenCV, PaddleOCR and scikit-learn.
- Data: PostgreSQL for application and incident data; Redis for temporary session state and caching; Qdrant for vectors; Neo4j for separate threat and guidance graphs.
- Infrastructure: Docker, GitHub Actions and pytest.
- External model names, endpoints and credentials are configuration values, never source constants.

Dependencies are added only when the corresponding phase needs them.

## 6. Module responsibilities

| Module | Responsibility |
| --- | --- |
| `backend/app/config` | Typed configuration, environment parsing and safe defaults. |
| `backend/app/gateway` | Authentication boundary, consent, rate limits and WebSocket transport. |
| `backend/app/incident` | Session lifecycle, versioned incident state, evidence metadata and state transitions as the source of truth. |
| `backend/app/db` | SQLAlchemy engine/session boundary and declarative persistence base. |
| `backend/app/extraction` | Redacted text/transcript contracts, deterministic sensitive-data redaction and conservative entity parsing. ASR/OCR remain later. |
| `backend/app/router` | SLM classification, signal extraction and retrieval-query formation. |
| `backend/app/behaviour` | Behavioural signals, sequence stages and multilingual model adapters. |
| `backend/app/vision` | Document and currency analysis; stretch scope. |
| `backend/app/linkpay` | Safe Link, redirect, QR and UPI intent analysis. |
| `backend/app/orchestrator` | Specialist selection, parallel calls, timeouts and failure isolation. |
| `backend/app/risk` | Score fusion, calibration, uncertainty and deterministic intervention policy. |
| `backend/app/knowledge` | Provenance-aware KG-RAG over Neo4j and Qdrant. |
| `backend/app/assistant` | Configurable Gemini client with prompt-injection defenses and no action execution. |
| `backend/app/reporting` | User-reviewed incident report drafts; no automatic submission. |
| `backend/app/threat_intel` | Provenance-aware entities and updates; no automatic fraud verdicts. |
| `backend/app/learning` | Labelling and offline evaluation/retraining workflows only. |
| `frontend/` | Consent, chat, live mode, uploads, emergency path and user-confirmed actions. |

## 7. Specialist contract

Every specialist returns a validated response with `status` equal to `OK`, `ABSTAIN` or `ERROR`. `ABSTAIN` and `ERROR` are never converted into a score of zero or treated as evidence of safety. See [API_CONTRACTS.md](./API_CONTRACTS.md).

## 8. Behaviour model

The first baseline is TF-IDF plus logistic regression. Candidate signals are authority impersonation, pressure, isolation, financial manipulation, identity allegation and procedural irregularity. Stages are credibility, fear, urgency, isolation and financial action; stages may be skipped or reordered. A Transformer may be integrated only after independently beating the baseline on a leakage-resistant evaluation split.

## 9. Intervention states

| State | Minimum protection |
| --- | --- |
| Suspicious contact | Warn and explain detected evidence. |
| Coercion detected | Encourage disengaging. |
| Credentials requested | Tell the user not to disclose credentials. |
| Credentials shared | Contact the bank and secure accounts. |
| Payment initiated | Contact the bank now. |
| Money transferred | Call 1930 and the bank; preserve evidence. |

## 10. Build phases and acceptance criteria

| Phase | Scope | Exit criteria |
| --- | --- | --- |
| 0 | Foundations and documentation | Required docs, contracts, decisions and initial structure are consistent. |
| 1 | Backend skeleton and configuration | FastAPI app starts, typed settings validate, health endpoint is tested. |
| 2 | Incident and session management | Versioned incident state, consent and persistence boundaries are tested. |
| 3 | Evidence extraction | Transcript input, redaction and entity extraction contracts are tested with fixtures. |
| 4 | Behavioural detection | Baseline signals/stages, multilingual fixtures and abstention behaviour pass tests. |
| 5 | Risk fusion and policy | Uncertainty-aware fusion and emergency rules pass safety tests, including service failure. |
| 6 | Real-time audio | Consent-gated incremental processing and WebSocket updates meet measured targets. |
| 7 | Knowledge Graph RAG | Threat/guidance graph separation, provenance and retrieval failure fallback are tested. |
| 8 | SLM router and Gemini | Routing, prompt boundaries, timeouts and static fallback are tested with mocks. |
| 9 | Safe Link and QR/UPI | SSRF protection, redirect limits and intent analysis pass adversarial tests. |
| 10 | Screen and visual protection | Desktop-only capture consent, redaction and deletion are tested. |
| 11 | Reporting and threat intelligence | Draft-only reporting and provenance-aware updates are tested. |
| 12 | Frontend and integration | End-to-end consent, warning, emergency and confirmation flows pass. |
| 13 | Evaluation, security and deployment | Metrics, threat model, CI, deployment and rollback checks are documented and passing. |

### Phase 2 implementation boundary

Phase 2 persists incident, session and evidence metadata with SQLAlchemy 2.x and provides an Alembic baseline. SQLite is used for isolated tests; PostgreSQL-compatible URLs are supported by the engine configuration. Raw audio, images, documents, URLs and AI-derived content are out of scope. Authentication, consent records, uploads, Redis and Neo4j are deferred.

### Phase 3 implementation boundary

Phase 3 accepts only user-provided text or transcript segments. It redacts configured credential, payment-card and identity-number patterns before extraction or persistence, carries keyword context across contiguous segments without storing the secret, extracts phone numbers, UPI IDs, URLs and money amounts without fetching or executing them, and stores only redacted text plus derived metadata in the existing evidence JSON column. Concurrent duplicate segment writes are rejected by the existing evidence identifier primary key and mapped to the segment conflict contract. No schema migration is needed; Alembic revision `0001_create_incident_schema` remains unchanged.

Only one phase is implemented at a time. The next phase starts only after the current phase’s exit criteria pass or a blocker is documented.
