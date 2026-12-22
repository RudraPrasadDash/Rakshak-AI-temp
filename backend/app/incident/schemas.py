"""Pydantic request and response schemas for incidents, sessions and evidence."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from backend.app.incident.models import (
    EvidenceType,
    IncidentStatus,
    IncidentType,
    ProcessingStatus,
    RiskLevel,
    SessionStatus,
)


class IncidentCreate(BaseModel):
    user_id: str | None = Field(default=None, max_length=255)
    incident_type: IncidentType
    metadata: dict[str, Any] = Field(default_factory=dict)


class IncidentUpdate(BaseModel):
    expected_version: int = Field(ge=1)
    incident_type: IncidentType | None = None
    status: IncidentStatus | None = None
    risk_level: RiskLevel | None = None
    metadata: dict[str, Any] | None = None


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    incident_id: str
    user_id: str | None
    incident_type: IncidentType
    status: IncidentStatus
    risk_level: RiskLevel
    created_at: datetime
    updated_at: datetime
    version: int
    metadata: dict[str, Any]
    evidence_ids: list[str] = Field(default_factory=list)


class CloseRequest(BaseModel):
    expected_version: int = Field(ge=1)


class SessionCreate(BaseModel):
    metadata: dict[str, Any] = Field(default_factory=dict)


class SessionUpdate(BaseModel):
    expected_version: int = Field(ge=1)
    status: SessionStatus | None = None
    metadata: dict[str, Any] | None = None


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    session_id: str
    incident_id: str
    status: SessionStatus
    created_at: datetime
    updated_at: datetime
    version: int
    metadata: dict[str, Any]


class EvidenceCreate(BaseModel):
    evidence_id: str | None = Field(default=None, min_length=1, max_length=36)
    session_id: str | None = Field(default=None, min_length=1, max_length=36)
    evidence_type: EvidenceType
    source: str = Field(min_length=1, max_length=255)
    timestamp: datetime | None = None
    processing_status: ProcessingStatus = ProcessingStatus.PENDING
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    evidence_id: str
    incident_id: str
    session_id: str | None
    evidence_type: EvidenceType
    source: str
    timestamp: datetime
    processing_status: ProcessingStatus
    metadata: dict[str, Any]
