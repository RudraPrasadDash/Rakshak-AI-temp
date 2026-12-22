"""Incident, session and evidence REST endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.extraction.contracts import (
    ExtractionResult,
    SequenceDisposition,
    TextSegment,
)
from backend.app.extraction.errors import (
    SegmentIncidentMismatchError,
    SegmentSequenceConflictError,
)
from backend.app.extraction.service import ExtractionService
from backend.app.incident.errors import EvidenceConflictError
from backend.app.incident.models import EvidenceType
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
    "/incidents/{incident_id}/segments",
    response_model=ExtractionResult,
    status_code=201,
)
def process_segment(
    incident_id: str,
    payload: TextSegment,
    incident_service: IncidentService = Depends(service),
) -> ExtractionResult:
    if payload.incident_id != incident_id:
        raise SegmentIncidentMismatchError()

    evidence = incident_service.list_evidence(incident_id)
    known_sequences = {
        int(item.metadata["segment_sequence"])
        for item in evidence
        if item.metadata.get("segment_sequence") is not None
    }
    latest_sequence = max(known_sequences, default=0)
    pending_sensitive = next(
        (
            item.metadata.get("pending_sensitive")
            for item in evidence
            if item.metadata.get("segment_sequence") == latest_sequence
        ),
        None,
    )
    extraction_service = ExtractionService()
    result = extraction_service.process_segment(
        payload, known_sequences, pending_sensitive=pending_sensitive
    )
    if result.sequence_disposition is not SequenceDisposition.ACCEPTED:
        raise SegmentSequenceConflictError(result.sequence_disposition.value)

    persisted_metadata = extraction_service.persisted_metadata(result)
    try:
        incident_service.add_evidence(
            incident_id,
            EvidenceCreate(
                evidence_id=extraction_service.evidence_id(payload),
                session_id=payload.session_id,
                evidence_type=EvidenceType.TEXT,
                source=payload.source_type.value,
                timestamp=result.processed_at,
                metadata=persisted_metadata.model_dump(mode="json"),
            ),
        )
    except EvidenceConflictError as exc:
        raise SegmentSequenceConflictError("DUPLICATE") from exc
    return result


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
