"""SQLAlchemy persistence models and incident enums."""

from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base


class IncidentType(StrEnum):
    SUSPICIOUS_CALL = "SUSPICIOUS_CALL"
    UPI_PAYMENT_FRAUD = "UPI_PAYMENT_FRAUD"
    PHISHING = "PHISHING"
    QR_CODE_FRAUD = "QR_CODE_FRAUD"
    IDENTITY_THEFT = "IDENTITY_THEFT"
    DIGITAL_ARREST = "DIGITAL_ARREST"
    DOCUMENT_FRAUD = "DOCUMENT_FRAUD"
    OTHER = "OTHER"


class IncidentStatus(StrEnum):
    OPEN = "OPEN"
    ANALYZING = "ANALYZING"
    NEEDS_MORE_EVIDENCE = "NEEDS_MORE_EVIDENCE"
    HIGH_RISK = "HIGH_RISK"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class RiskLevel(StrEnum):
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class SessionStatus(StrEnum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class EvidenceType(StrEnum):
    TEXT = "TEXT"
    AUDIO = "AUDIO"
    IMAGE = "IMAGE"
    DOCUMENT = "DOCUMENT"
    URL = "URL"
    PHONE_NUMBER = "PHONE_NUMBER"
    QR_CODE = "QR_CODE"
    PAYMENT_IDENTIFIER = "PAYMENT_IDENTIFIER"


class ProcessingStatus(StrEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"


class Incident(Base):
    __tablename__ = "incidents"

    incident_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    incident_type: Mapped[IncidentType] = mapped_column(
        SqlEnum(IncidentType, name="incident_type"), nullable=False
    )
    status: Mapped[IncidentStatus] = mapped_column(
        SqlEnum(IncidentStatus, name="incident_status"), nullable=False
    )
    risk_level: Mapped[RiskLevel] = mapped_column(
        SqlEnum(RiskLevel, name="risk_level"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    incident_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSON, nullable=False, default=dict
    )

    sessions: Mapped[list["IncidentSession"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )
    evidence: Mapped[list["Evidence"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )


class IncidentSession(Base):
    __tablename__ = "incident_sessions"

    session_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    incident_id: Mapped[str] = mapped_column(
        ForeignKey("incidents.incident_id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[SessionStatus] = mapped_column(
        SqlEnum(SessionStatus, name="session_status"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    session_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSON, nullable=False, default=dict
    )

    incident: Mapped[Incident] = relationship(back_populates="sessions")
    evidence: Mapped[list["Evidence"]] = relationship(back_populates="session")


class Evidence(Base):
    __tablename__ = "evidence"
    __table_args__ = (
        UniqueConstraint("incident_id", "evidence_id", name="uq_evidence_incident_id"),
    )

    evidence_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    incident_id: Mapped[str] = mapped_column(
        ForeignKey("incidents.incident_id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_id: Mapped[str | None] = mapped_column(
        ForeignKey("incident_sessions.session_id", ondelete="SET NULL"), nullable=True, index=True
    )
    evidence_type: Mapped[EvidenceType] = mapped_column(
        SqlEnum(EvidenceType, name="evidence_type"), nullable=False
    )
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    processing_status: Mapped[ProcessingStatus] = mapped_column(
        SqlEnum(ProcessingStatus, name="processing_status"), nullable=False
    )
    evidence_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSON, nullable=False, default=dict
    )

    incident: Mapped[Incident] = relationship(back_populates="evidence")
    session: Mapped[IncidentSession | None] = relationship(back_populates="evidence")
