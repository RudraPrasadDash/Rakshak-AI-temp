"""Incident/session domain rules and orchestration."""

from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.incident.errors import (
    EvidenceConflictError,
    IncidentConflictError,
    IncidentNotFoundError,
    InvalidStateTransitionError,
    SessionConflictError,
    SessionIncidentMismatchError,
    SessionNotFoundError,
)
from backend.app.incident.models import (
    Evidence,
    Incident,
    IncidentSession,
    IncidentStatus,
    IncidentType,
    ProcessingStatus,
    RiskLevel,
    SessionStatus,
)
from backend.app.incident.repository import IncidentRepository, utc_now
from backend.app.incident.schemas import (
    EvidenceCreate,
    EvidenceResponse,
    IncidentCreate,
    IncidentResponse,
    IncidentUpdate,
    SessionCreate,
    SessionResponse,
    SessionUpdate,
)


ALLOWED_INCIDENT_TRANSITIONS: dict[IncidentStatus, frozenset[IncidentStatus]] = {
    IncidentStatus.OPEN: frozenset(
        {
            IncidentStatus.ANALYZING,
            IncidentStatus.NEEDS_MORE_EVIDENCE,
            IncidentStatus.HIGH_RISK,
            IncidentStatus.CLOSED,
        }
    ),
    IncidentStatus.ANALYZING: frozenset(
        {
            IncidentStatus.NEEDS_MORE_EVIDENCE,
            IncidentStatus.HIGH_RISK,
            IncidentStatus.RESOLVED,
            IncidentStatus.CLOSED,
        }
    ),
    IncidentStatus.NEEDS_MORE_EVIDENCE: frozenset(
        {
            IncidentStatus.ANALYZING,
            IncidentStatus.HIGH_RISK,
            IncidentStatus.RESOLVED,
            IncidentStatus.CLOSED,
        }
    ),
    IncidentStatus.HIGH_RISK: frozenset(
        {IncidentStatus.ANALYZING, IncidentStatus.RESOLVED, IncidentStatus.CLOSED}
    ),
    IncidentStatus.RESOLVED: frozenset({IncidentStatus.CLOSED}),
    IncidentStatus.CLOSED: frozenset(),
}


class IncidentService:
    """Application service for the Phase 2 incident intelligence foundation."""

    def __init__(self, db: Session) -> None:
        self.repository = IncidentRepository(db)

    def create_incident(self, payload: IncidentCreate) -> IncidentResponse:
        now = utc_now()
        incident = Incident(
            incident_id=str(uuid4()),
            user_id=payload.user_id,
            incident_type=payload.incident_type,
            status=IncidentStatus.OPEN,
            risk_level=RiskLevel.INSUFFICIENT_EVIDENCE,
            created_at=now,
            updated_at=now,
            version=1,
            incident_metadata=payload.metadata,
        )
        return self._incident_response(self.repository.create_incident(incident))

    def get_incident(self, incident_id: str) -> IncidentResponse:
        incident = self.repository.get_incident(incident_id)
        if incident is None:
            raise IncidentNotFoundError(incident_id)
        return self._incident_response(incident)

    def list_incidents(self, user_id: str | None, limit: int) -> list[IncidentResponse]:
        return [
            self._incident_response(incident)
            for incident in self.repository.list_incidents(user_id, limit)
        ]

    def update_incident(
        self, incident_id: str, payload: IncidentUpdate
    ) -> IncidentResponse:
        incident = self.repository.get_incident(incident_id)
        if incident is None:
            raise IncidentNotFoundError(incident_id)
        if incident.version != payload.expected_version:
            raise IncidentConflictError(incident_id)
        if payload.status is not None and payload.status != incident.status:
            allowed = ALLOWED_INCIDENT_TRANSITIONS[incident.status]
            if payload.status not in allowed:
                raise InvalidStateTransitionError(incident.status.value, payload.status.value)
        values = self._incident_update_values(payload)
        if not values:
            return self._incident_response(incident)
        found, changed = self.repository.update_incident(
            incident_id, payload.expected_version, values
        )
        if not found:
            raise IncidentNotFoundError(incident_id)
        if not changed:
            raise IncidentConflictError(incident_id)
        return self.get_incident(incident_id)

    def close_incident(self, incident_id: str, expected_version: int) -> IncidentResponse:
        return self.update_incident(
            incident_id,
            IncidentUpdate(expected_version=expected_version, status=IncidentStatus.CLOSED),
        )

    def create_session(self, incident_id: str, payload: SessionCreate) -> SessionResponse:
        self._require_incident(incident_id)
        now = utc_now()
        incident_session = IncidentSession(
            session_id=str(uuid4()),
            incident_id=incident_id,
            status=SessionStatus.OPEN,
            created_at=now,
            updated_at=now,
            version=1,
            session_metadata=payload.metadata,
        )
        return self._session_response(self.repository.create_session(incident_session))

    def get_session(self, incident_id: str, session_id: str) -> SessionResponse:
        incident_session = self._require_session(session_id)
        self._ensure_session_incident(incident_session, incident_id)
        return self._session_response(incident_session)

    def list_sessions(self, incident_id: str) -> list[SessionResponse]:
        self._require_incident(incident_id)
        return [
            self._session_response(item)
            for item in self.repository.list_sessions(incident_id)
        ]

    def update_session(
        self, incident_id: str, session_id: str, payload: SessionUpdate
    ) -> SessionResponse:
        incident_session = self._require_session(session_id)
        self._ensure_session_incident(incident_session, incident_id)
        if incident_session.version != payload.expected_version:
            raise SessionConflictError(session_id)
        if (
            payload.status is not None
            and payload.status != incident_session.status
            and not (
                incident_session.status == SessionStatus.OPEN
                and payload.status == SessionStatus.CLOSED
            )
        ):
            raise InvalidStateTransitionError(
                incident_session.status.value, payload.status.value
            )
        values: dict[str, Any] = {}
        if payload.status is not None:
            values["status"] = payload.status
        if payload.metadata is not None:
            values["session_metadata"] = payload.metadata
        if not values:
            return self._session_response(incident_session)
        found, changed = self.repository.update_session(
            session_id, payload.expected_version, values
        )
        if not found:
            raise SessionNotFoundError(session_id)
        if not changed:
            raise SessionConflictError(session_id)
        return self.get_session(incident_id, session_id)

    def close_session(
        self, incident_id: str, session_id: str, expected_version: int
    ) -> SessionResponse:
        return self.update_session(
            incident_id,
            session_id,
            SessionUpdate(expected_version=expected_version, status=SessionStatus.CLOSED),
        )

    def add_evidence(self, incident_id: str, payload: EvidenceCreate) -> EvidenceResponse:
        self._require_incident(incident_id)
        if payload.session_id is not None:
            incident_session = self._require_session(payload.session_id)
            self._ensure_session_incident(incident_session, incident_id)
        evidence_id = payload.evidence_id or str(uuid4())
        evidence = Evidence(
            evidence_id=evidence_id,
            incident_id=incident_id,
            session_id=payload.session_id,
            evidence_type=payload.evidence_type,
            source=payload.source,
            timestamp=payload.timestamp or utc_now(),
            processing_status=payload.processing_status,
            evidence_metadata=payload.metadata,
        )
        try:
            created = self.repository.create_evidence(evidence)
        except IntegrityError as exc:
            raise EvidenceConflictError(evidence_id) from exc
        return self._evidence_response(created)

    def list_evidence(self, incident_id: str) -> list[EvidenceResponse]:
        self._require_incident(incident_id)
        return [
            self._evidence_response(item)
            for item in self.repository.list_evidence(incident_id)
        ]

    def _require_incident(self, incident_id: str) -> Incident:
        incident = self.repository.get_incident(incident_id)
        if incident is None:
            raise IncidentNotFoundError(incident_id)
        return incident

    def _require_session(self, session_id: str) -> IncidentSession:
        incident_session = self.repository.get_session(session_id)
        if incident_session is None:
            raise SessionNotFoundError(session_id)
        return incident_session

    @staticmethod
    def _ensure_session_incident(incident_session: IncidentSession, incident_id: str) -> None:
        if incident_session.incident_id != incident_id:
            raise SessionIncidentMismatchError(incident_session.session_id)

    @staticmethod
    def _incident_update_values(payload: IncidentUpdate) -> dict[str, Any]:
        values: dict[str, Any] = {}
        if payload.incident_type is not None:
            values["incident_type"] = payload.incident_type
        if payload.status is not None:
            values["status"] = payload.status
        if payload.risk_level is not None:
            values["risk_level"] = payload.risk_level
        if payload.metadata is not None:
            values["incident_metadata"] = payload.metadata
        return values

    @staticmethod
    def _incident_response(incident: Incident) -> IncidentResponse:
        return IncidentResponse(
            incident_id=incident.incident_id,
            user_id=incident.user_id,
            incident_type=incident.incident_type,
            status=incident.status,
            risk_level=incident.risk_level,
            created_at=incident.created_at,
            updated_at=incident.updated_at,
            version=incident.version,
            metadata=incident.incident_metadata,
            evidence_ids=[item.evidence_id for item in incident.evidence],
        )

    @staticmethod
    def _session_response(incident_session: IncidentSession) -> SessionResponse:
        return SessionResponse(
            session_id=incident_session.session_id,
            incident_id=incident_session.incident_id,
            status=incident_session.status,
            created_at=incident_session.created_at,
            updated_at=incident_session.updated_at,
            version=incident_session.version,
            metadata=incident_session.session_metadata,
        )

    @staticmethod
    def _evidence_response(evidence: Evidence) -> EvidenceResponse:
        return EvidenceResponse(
            evidence_id=evidence.evidence_id,
            incident_id=evidence.incident_id,
            session_id=evidence.session_id,
            evidence_type=evidence.evidence_type,
            source=evidence.source,
            timestamp=evidence.timestamp,
            processing_status=evidence.processing_status,
            metadata=evidence.evidence_metadata,
        )
