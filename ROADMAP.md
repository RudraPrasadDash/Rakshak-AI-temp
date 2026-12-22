# Rakshak AI Roadmap

## Status

- **Current phase:** Phase 3 complete — Evidence extraction
- **Overall completion:** Phases 0–3 complete; redacted text extraction and privacy tests are implemented
- **Blocked tasks:** None
- **Architecture diagram:** `rakshak_v3_architecture.png` is referenced by AGENTS.md but absent from the repository

## Completed phases

- Phase 0 — Foundations and documentation (2026-12-22)
- Phase 1 — Backend skeleton and configuration (2026-12-22)
- Phase 2 — Incident and session management (2026-12-22)
- Phase 3 — Evidence extraction (2026-12-22)

## Current phase

Phase 3 provides independent text/transcript contracts, multilingual deterministic redaction, conservative entity extraction, segment ordering and a thin persistence API. It does not process audio/images, infer risk, fetch URLs or call AI services.

## Next phase

**Phase 4 — Behavioural threat detection.** Define behavioural signals and baseline evaluation over already-redacted extracted text. Do not add streaming audio, RAG or Gemini.

## Later phases

1. Incident and session management
2. Evidence extraction
3. Behavioural threat detection
4. Risk fusion and policy engine
5. Real-time audio processing
6. Knowledge Graph RAG
7. SLM router and Gemini assistant
8. Safe Link and QR/UPI analysis
9. Screen sharing and visual protection
10. Reporting and threat intelligence
11. Frontend and complete integration
12. Evaluation, security and deployment
