"""Extraction API errors."""

from backend.app.core.exceptions import AppError


class SegmentIncidentMismatchError(AppError):
    def __init__(self) -> None:
        super().__init__(
            "SEGMENT_INCIDENT_MISMATCH",
            "Segment incident does not match the URL incident.",
            409,
        )


class SegmentSequenceConflictError(AppError):
    def __init__(self, disposition: str) -> None:
        code = (
            "DUPLICATE_SEGMENT"
            if disposition == "DUPLICATE"
            else "OUT_OF_ORDER_SEGMENT"
        )
        super().__init__(
            code,
            f"Segment sequence was {disposition.lower()} and was not persisted.",
            409,
        )
