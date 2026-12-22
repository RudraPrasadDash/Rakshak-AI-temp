"""Persistence operations for incident, session and evidence records."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from backend.app.incident.models import Evidence, Incident, IncidentSession


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class IncidentRepository:
    """Small repository around one SQLAlchemy session."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_incident(self, incident: Incident) -> Incident:
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)
        return incident

    def get_incident(self, incident_id: str) -> Incident | None:
        statement = (
            select(Incident)
            .options(selectinload(Incident.evidence), selectinload(Incident.sessions))
            .where(Incident.incident_id == incident_id)
        )
        return self.db.execute(statement).scalar_one_or_none()

    def list_incidents(self, user_id: str | None, limit: int) -> list[Incident]:
        statement = select(Incident).order_by(Incident.created_at.desc()).limit(limit)
        if user_id is not None:
            statement = statement.where(Incident.user_id == user_id)
        return list(self.db.execute(statement).scalars())

    def update_incident(
        self,
        incident_id: str,
        expected_version: int,
        values: dict[str, Any],
    ) -> tuple[bool, bool]:
        """Update only the expected version and return (found, changed)."""

        values = {**values, "updated_at": utc_now(), "version": Incident.version + 1}
        statement = (
            update(Incident)
            .where(
                Incident.incident_id == incident_id,
                Incident.version == expected_version,
            )
            .values(**values)
        )
        result = self.db.execute(statement)
        if result.rowcount != 1:
            exists = self.db.execute(
                select(Incident.incident_id).where(Incident.incident_id == incident_id)
            ).scalar_one_or_none()
            self.db.rollback()
            return exists is not None, False
        self.db.commit()
        return True, True

    def create_session(self, incident_session: IncidentSession) -> IncidentSession:
        self.db.add(incident_session)
        self.db.commit()
        self.db.refresh(incident_session)
        return incident_session

    def get_session(self, session_id: str) -> IncidentSession | None:
        return self.db.execute(
            select(IncidentSession).where(IncidentSession.session_id == session_id)
        ).scalar_one_or_none()

    def list_sessions(self, incident_id: str) -> list[IncidentSession]:
        return list(
            self.db.execute(
                select(IncidentSession)
                .where(IncidentSession.incident_id == incident_id)
                .order_by(IncidentSession.created_at.asc())
            ).scalars()
        )

    def update_session(
        self,
        session_id: str,
        expected_version: int,
        values: dict[str, Any],
    ) -> tuple[bool, bool]:
        values = {**values, "updated_at": utc_now(), "version": IncidentSession.version + 1}
        statement = (
            update(IncidentSession)
            .where(
                IncidentSession.session_id == session_id,
                IncidentSession.version == expected_version,
            )
            .values(**values)
        )
        result = self.db.execute(statement)
        if result.rowcount != 1:
            exists = self.db.execute(
                select(IncidentSession.session_id).where(
                    IncidentSession.session_id == session_id
                )
            ).scalar_one_or_none()
            self.db.rollback()
            return exists is not None, False
        self.db.commit()
        return True, True

    def create_evidence(self, evidence: Evidence) -> Evidence:
        try:
            self.db.add(evidence)
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise
        self.db.refresh(evidence)
        return evidence

    def list_evidence(self, incident_id: str) -> list[Evidence]:
        return list(
            self.db.execute(
                select(Evidence)
                .where(Evidence.incident_id == incident_id)
                .order_by(Evidence.timestamp.asc())
            ).scalars()
        )
