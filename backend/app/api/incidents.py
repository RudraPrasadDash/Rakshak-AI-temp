"""Incident, session and evidence REST endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.incident.schemas import (
    CloseRequest,
    EvidenceCreate,
    EvidenceResponse,
    IncidentCreate,
    IncidentResponse,
    IncidentUpdate,
    SessionCreate,
    SessionResponse,
    SessionUpdate,
)
from backend.app.incident.service import IncidentService

router = APIRouter(prefix="/api/v1", tags=["incidents"])


def service(db: Session = Depends(get_db)) -> IncidentService:
    return IncidentService(db)


@router.post("/incidents", response_model=IncidentResponse, status_code=201)
def create_incident(
    payload: IncidentCreate, incident_service: IncidentService = Depends(service)
) -> IncidentResponse:
    return incident_service.create_incident(payload)


@router.get("/incidents", response_model=list[IncidentResponse])
def list_incidents(
    user_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=100),
    incident_service: IncidentService = Depends(service),
) -> list[IncidentResponse]:
    return incident_service.list_incidents(user_id, limit)


@router.get("/incidents/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: str, incident_service: IncidentService = Depends(service)
) -> IncidentResponse:
    return incident_service.get_incident(incident_id)


@router.patch("/incidents/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: str,
    payload: IncidentUpdate,
    incident_service: IncidentService = Depends(service),
) -> IncidentResponse:
    return incident_service.update_incident(incident_id, payload)


@router.post("/incidents/{incident_id}/close", response_model=IncidentResponse)
def close_incident(
    incident_id: str,
    payload: CloseRequest,
    incident_service: IncidentService = Depends(service),
) -> IncidentResponse:
    return incident_service.close_incident(incident_id, payload.expected_version)


@router.post(
    "/incidents/{incident_id}/evidence",
    response_model=EvidenceResponse,
    status_code=201,
)
def add_evidence(
    incident_id: str,
    payload: EvidenceCreate,
    incident_service: IncidentService = Depends(service),
) -> EvidenceResponse:
    return incident_service.add_evidence(incident_id, payload)


@router.get("/incidents/{incident_id}/evidence", response_model=list[EvidenceResponse])
def list_evidence(
    incident_id: str, incident_service: IncidentService = Depends(service)
) -> list[EvidenceResponse]:
    return incident_service.list_evidence(incident_id)


@router.post(
    "/incidents/{incident_id}/sessions",
    response_model=SessionResponse,
    status_code=201,
)
def create_session(
    incident_id: str,
    payload: SessionCreate,
    incident_service: IncidentService = Depends(service),
) -> SessionResponse:
    return incident_service.create_session(incident_id, payload)


@router.get("/incidents/{incident_id}/sessions", response_model=list[SessionResponse])
def list_sessions(
    incident_id: str, incident_service: IncidentService = Depends(service)
) -> list[SessionResponse]:
    return incident_service.list_sessions(incident_id)


@router.get(
    "/incidents/{incident_id}/sessions/{session_id}", response_model=SessionResponse
)
def get_session(
    incident_id: str,
    session_id: str,
    incident_service: IncidentService = Depends(service),
) -> SessionResponse:
    return incident_service.get_session(incident_id, session_id)


@router.patch(
    "/incidents/{incident_id}/sessions/{session_id}", response_model=SessionResponse
)
def update_session(
    incident_id: str,
    session_id: str,
    payload: SessionUpdate,
    incident_service: IncidentService = Depends(service),
) -> SessionResponse:
    return incident_service.update_session(incident_id, session_id, payload)


@router.post(
    "/incidents/{incident_id}/sessions/{session_id}/close",
    response_model=SessionResponse,
)
def close_session(
    incident_id: str,
    session_id: str,
    payload: CloseRequest,
    incident_service: IncidentService = Depends(service),
) -> SessionResponse:
    return incident_service.close_session(incident_id, session_id, payload.expected_version)
