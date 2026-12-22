"""Incident-domain errors mapped to consistent API errors."""

from backend.app.core.exceptions import AppError


class IncidentNotFoundError(AppError):
    def __init__(self, incident_id: str) -> None:
        super().__init__("INCIDENT_NOT_FOUND", f"Incident '{incident_id}' was not found.", 404)


class SessionNotFoundError(AppError):
    def __init__(self, session_id: str) -> None:
        super().__init__("SESSION_NOT_FOUND", f"Session '{session_id}' was not found.", 404)


class EvidenceNotFoundError(AppError):
    def __init__(self, evidence_id: str) -> None:
        super().__init__("EVIDENCE_NOT_FOUND", f"Evidence '{evidence_id}' was not found.", 404)


class IncidentConflictError(AppError):
    def __init__(self, incident_id: str) -> None:
        super().__init__(
            "INCIDENT_VERSION_CONFLICT",
            f"Incident '{incident_id}' was modified; reload before retrying.",
            409,
        )


class SessionConflictError(AppError):
    def __init__(self, session_id: str) -> None:
        super().__init__(
            "SESSION_VERSION_CONFLICT",
            f"Session '{session_id}' was modified; reload before retrying.",
            409,
        )


class InvalidStateTransitionError(AppError):
    def __init__(self, current: str, requested: str) -> None:
        super().__init__(
            "INVALID_STATE_TRANSITION",
            f"Cannot transition from '{current}' to '{requested}'.",
            409,
        )


class EvidenceConflictError(AppError):
    def __init__(self, evidence_id: str) -> None:
        super().__init__(
            "EVIDENCE_ALREADY_EXISTS",
            f"Evidence '{evidence_id}' is already registered for this incident.",
            409,
        )


class SessionIncidentMismatchError(AppError):
    def __init__(self, session_id: str) -> None:
        super().__init__(
            "SESSION_INCIDENT_MISMATCH",
            f"Session '{session_id}' does not belong to this incident.",
            409,
        )
