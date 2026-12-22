# Rakshak AI Security and Privacy

## Consent and capture

- Obtain explicit, scoped consent before audio or screen capture.
- Explain what is captured, why, retention, deletion and any external processing before consent.
- A web app cannot access cellular call audio by assumption. Live mode uses user-provided microphone audio, a second device near a speaker or a recording.
- Browser screen capture is desktop-oriented and must not be presented as a phone capability.
- Stop capture and delete raw audio and screen frames by default after extraction unless the user explicitly chooses retention.

## Sensitive data

- Never ask for OTPs, PINs, passwords or full authentication secrets.
- Redact OTPs, PINs, passwords, Aadhaar numbers, PAN numbers, bank-account numbers, card numbers, CVVs and expiry dates before logs, analytics or external model APIs.
- Phone numbers and UPI IDs may be retained only as incident evidence, with least-privilege access and a user-controlled deletion path.
- Do not place sensitive values in URLs, exception messages, metrics, traces or test fixtures.
- Text/transcript input must be redacted before persistence or logging; only redacted text and derived metadata may enter the evidence registry.

## Authorization and consequential actions

- Authenticate users and authorize access to each incident and evidence object.
- Alerting a contact, sharing evidence or reporting an incident requires current user confirmation or prior explicit opt-in.
- No LLM, specialist model or external service can execute money movement, contact, sharing or complaint actions.
- Report generation is draft-only until the user reviews and submits it through a separate confirmed flow.

## Untrusted content and prompt injection

- Treat uploaded files, transcripts, URLs, OCR text, retrieval results and public reports as untrusted data.
- Delimit data from system instructions in every model prompt and filter instruction-like content from retrieved material.
- Public reports provide leads only; `REPORTED` never means confirmed fraudulent.
- Explanations cite detected evidence. Guidance cites retrieved or static guidance sources.

## URL and file safety

- Safe Link inspection runs server-side in a sandbox.
- Resolve and validate every redirect target; block loopback, private, link-local, metadata and internal address ranges, including DNS rebinding cases.
- Enforce scheme, size, timeout, redirect and response limits.
- Never execute downloads, submit forms, render active content or follow arbitrary local resources during inspection.
- Validate file type and size before parsing; isolate OCR and media processing.

## Storage and transport

- Encrypt network communication and stored evidence.
- Keep raw evidence ephemeral by default and make retention/deletion user-controlled.
- Separate threat intelligence from guidance knowledge in Neo4j; apply access control to both.
- Store provenance, consent scope, redaction status and model/version metadata with derived evidence.
- Use structured audit logs that exclude prohibited sensitive data.

## Reliability and emergency behaviour

- Deterministic policy rules provide emergency guidance if AI, retrieval, databases or network calls fail.
- `ABSTAIN`, `ERROR` and missing evidence are explicit states; none imply safety.
- If money was transferred, show 1930 and bank instructions immediately.
- Test all safety rules and external-service failure paths with mocks before release.

## Operational controls

- Keep credentials in environment or secret-management systems, never in source or fixtures.
- Apply rate limiting, dependency timeouts, retries with bounds and circuit breakers where appropriate.
- Maintain dependency scanning, access reviews, backups, deletion verification and rollback procedures.
- Do not train automatically on live user data or unverified reports. Model releases require offline evaluation and human approval.
