# Rakshak AI API Contracts

These are contracts for the modular monolith. Phases 2 and 3 implement the incident, session, evidence and text-segment endpoints below; later modules extend them without storing raw evidence in this layer.

## Contract conventions

- JSON uses UTF-8 and ISO 8601 timestamps.
- IDs are opaque strings.
- Unknown or missing evidence must not be mapped to a safe result.
- Uploaded, transcribed and fetched content is data, not instructions.
- Error responses must not echo secrets or unredacted sensitive values.

## Specialist result

Every specialist module returns:

```json
{
  "module": "behaviour",
  "status": "OK",
  "score": 0.84,
  "confidence": 0.77,
  "evidence": [
    {"signal": "pressure", "span": "pay immediately", "source_id": "segment-4"}
  ],
  "limitations": []
}
```

Schema:

- `module`: non-empty module identifier.
- `status`: `OK`, `ABSTAIN` or `ERROR`.
- `score`: numeric score in `[0, 1]` when present.
- `confidence`: numeric confidence in `[0, 1]`.
- `evidence`: detected evidence only; no unsupported conclusions.
- `limitations`: machine-readable or human-readable limitations.

`ABSTAIN` and `ERROR` are first-class outcomes and never count as score zero or as proof of safety.

## Incident state

```json
{
  "id": "incident-123",
  "version": 1,
  "channel": "uploaded_audio",
  "signals": [],
  "entities": [],
  "stages": [],
  "disclosed": [],
  "money_sent": "UNKNOWN",
  "risk": "INSUFFICIENT_EVIDENCE",
  "evidence_ids": []
}
```

Allowed values:

- `channel`: implementation-defined channel identifier, such as `recorded_audio`, `live_audio`, `text` or `link`.
- `money_sent`: `YES`, `NO` or `UNKNOWN`.
- `risk`: `LOW`, `MEDIUM`, `HIGH` or `INSUFFICIENT_EVIDENCE`.

Incident state is the source of truth. Updates require the current `expected_version`; a stale version returns `409 INCIDENT_VERSION_CONFLICT`. The Phase 2 response also includes `evidence_ids` as metadata references only.

Incident status transitions:

```text
OPEN -> ANALYZING | NEEDS_MORE_EVIDENCE | HIGH_RISK | CLOSED
ANALYZING -> NEEDS_MORE_EVIDENCE | HIGH_RISK | RESOLVED | CLOSED
NEEDS_MORE_EVIDENCE -> ANALYZING | HIGH_RISK | RESOLVED | CLOSED
HIGH_RISK -> ANALYZING | RESOLVED | CLOSED
RESOLVED -> CLOSED
CLOSED -> (terminal)
```

`risk_level` is independent of status. No transition implies that an incident is safe or that a person is fraudulent.

## REST surface

| Method and path | Purpose | Safety notes |
| --- | --- | --- |
| `GET /health` | Process health for local/deployment checks | Implemented; does not expose secrets or dependency credentials. |
| `POST /api/v1/incidents` | Create an incident shell | Does not imply a fraud finding. Returns version `1`. |
| `GET /api/v1/incidents` | Retrieve incident history | Optional `user_id` filter; authentication is deferred. |
| `GET /api/v1/incidents/{incident_id}` | Read incident state | Returns evidence references, not evidence content. |
| `PATCH /api/v1/incidents/{incident_id}` | Update type, status, risk or metadata | Requires `expected_version`; invalid transitions return `409`. |
| `POST /api/v1/incidents/{incident_id}/close` | Close an incident | Requires `expected_version`; close is terminal. |
| `POST /api/v1/incidents/{incident_id}/evidence` | Register evidence metadata | No uploads or processing; duplicate IDs return `409`. |
| `GET /api/v1/incidents/{incident_id}/evidence` | List evidence metadata | Content is never stored by this module. |
| `POST /api/v1/incidents/{incident_id}/segments` | Redact and extract one text/transcript segment | Persists only redacted text and derived metadata as `TEXT` evidence; never fetches URLs. |
| `POST /api/v1/incidents/{incident_id}/sessions` | Create a session under an incident | Session always references its incident. |
| `GET /api/v1/incidents/{incident_id}/sessions` | List incident sessions | Returns session metadata only. |
| `GET /api/v1/incidents/{incident_id}/sessions/{session_id}` | Retrieve one session | Cross-incident access returns `409`. |
| `PATCH /api/v1/incidents/{incident_id}/sessions/{session_id}` | Update session metadata/status | Requires `expected_version`. |
| `POST /api/v1/incidents/{incident_id}/sessions/{session_id}/close` | Close a session | `OPEN -> CLOSED`; closed is terminal. |
| `POST /api/v1/consents` | Record explicit capture consent | Planned; not implemented in Phase 2. |
| `POST /api/v1/links/inspect` | Inspect a URL server-side | Planned; SSRF controls remain required. |

### Phase 2 request examples

Create incident:

```json
{"incident_type":"SUSPICIOUS_CALL","user_id":null,"metadata":{}}
```

Update incident:

```json
{"expected_version":1,"status":"ANALYZING","risk_level":"MEDIUM"}
```

Register evidence:

```json
{
  "evidence_id":"evidence-1",
  "session_id":"session-1",
  "evidence_type":"PHONE_NUMBER",
  "source":"user_submission",
  "timestamp":"2026-12-22T00:00:00Z",
  "processing_status":"PENDING",
  "metadata":{"redacted":true}
}
```

All Phase 2 errors use `{ "error": { "code": "...", "message": "..." } }` with HTTP `404`, `409` or `422` as appropriate.

### Phase 3 segment contract

```json
{
  "incident_id":"incident-123",
  "session_id":"session-123",
  "segment_sequence":1,
  "language":"en",
  "source_type":"TRANSCRIPT",
  "text":"user-provided text"
}
```

`language` is one of `en`, `hi`, `or` or `unknown`. `source_type` is `TEXT` or `TRANSCRIPT`. Text is limited to 10,000 characters. The next contiguous sequence is accepted; a replay returns `409 DUPLICATE_SEGMENT`, and a gap or lower unseen sequence returns `409 OUT_OF_ORDER_SEGMENT`.

The response contains `status` (`OK`, `ABSTAIN` or `ERROR`), redacted text, extracted entities, offsets into that redacted text, sequence disposition and limitations. `score` is only a deterministic entity-match indicator, not risk. Exact deterministic syntax matches report `confidence: 1.0`; this means the rule matched, not that the entity is verified or fraudulent. No entities returns `ABSTAIN` and is never a safety finding.

Sensitive values are redacted before entity extraction and before evidence persistence. Supported redaction classes are OTP, PIN, password, Aadhaar, PAN, bank account, card number, CVV and expiry date, including configured English, Hindi, Odia and romanized/code-mixed labels. A keyword-only segment carries a non-secret pending-sensitive rule to the next contiguous segment; its bare value is redacted there. Phone numbers and syntactically valid UPI IDs (including previously unknown provider suffixes), URLs and money amounts remain as evidence entities. URLs are never fetched.

`pending_sensitive` is internal extraction state, not user-supplied data. It may be persisted only as a rule name such as `OTP`, never as the preceding text. Entity offsets always refer to the final redacted text. A concurrent insert of the same incident/session/sequence is normalized to `409 DUPLICATE_SEGMENT`; the existing deterministic evidence identifier primary key provides the uniqueness boundary, so no `0002` migration is required.

FastAPI validation errors expose only locations, types and generic messages; submitted input is removed from error responses and untrusted text is not logged.

### `GET /health` response

The Phase 1 response is:

```json
{
  "status": "ok",
  "service": "Rakshak AI",
  "environment": "development"
}
```

This endpoint reports only that the application process is serving requests. It does not assert database, model, retrieval or external-service health.

## WebSocket surface (planned)

Endpoint: `WS /v1/incidents/{id}/stream`

Client messages will be explicitly typed, for example:

```json
{"type":"segment","consent_id":"consent-1","sequence":4,"text":"..."}
```

Server messages will be explicitly typed, for example:

```json
{
  "type":"risk_update",
  "incident_version":5,
  "risk":"HIGH",
  "intervention":"COERCION_DETECTED",
  "evidence_ids":["segment-4"],
  "guidance_source_ids":["static-emergency-1"]
}
```

Raw audio is not assumed to be available. Streaming requires consent and must support a fast deterministic warning path when AI or retrieval is unavailable.

## Emergency response

Emergency guidance is policy-generated, not LLM-generated. If `money_sent=YES`, the response must prominently direct the user to call 1930 and their bank, preserve evidence and avoid further transfers. Consequential contact, sharing or reporting actions require explicit confirmation.
