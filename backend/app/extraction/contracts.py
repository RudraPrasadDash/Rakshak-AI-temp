"""Validated extraction input/output contracts."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


MAX_SEGMENT_TEXT_LENGTH = 10_000


class SegmentLanguage(StrEnum):
    ENGLISH = "en"
    HINDI = "hi"
    ODIA = "or"
    UNKNOWN = "unknown"


class SegmentSourceType(StrEnum):
    TEXT = "TEXT"
    TRANSCRIPT = "TRANSCRIPT"


class ExtractionStatus(StrEnum):
    OK = "OK"
    ABSTAIN = "ABSTAIN"
    ERROR = "ERROR"


class SequenceDisposition(StrEnum):
    ACCEPTED = "ACCEPTED"
    DUPLICATE = "DUPLICATE"
    OUT_OF_ORDER = "OUT_OF_ORDER"


class EntityType(StrEnum):
    PHONE_NUMBER = "PHONE_NUMBER"
    UPI_ID = "UPI_ID"
    URL = "URL"
    MONEY_AMOUNT = "MONEY_AMOUNT"


class TextSegment(BaseModel):
    """A user-provided text/transcript segment; raw text is never persisted."""

    incident_id: str = Field(min_length=1, max_length=36)
    session_id: str = Field(min_length=1, max_length=36)
    segment_sequence: int = Field(ge=1)
    language: SegmentLanguage
    source_type: SegmentSourceType
    text: str = Field(min_length=1, max_length=MAX_SEGMENT_TEXT_LENGTH)


class ExtractedEntity(BaseModel):
    entity_type: EntityType
    value: str
    start: int = Field(ge=0)
    end: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)


class ExtractionResult(BaseModel):
    module: str = "extraction"
    status: ExtractionStatus
    score: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    incident_id: str
    session_id: str
    segment_sequence: int
    language: SegmentLanguage
    source_type: SegmentSourceType
    sequence_disposition: SequenceDisposition
    pending_sensitive: str | None = None
    redacted_text: str
    entities: list[ExtractedEntity] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    processed_at: datetime


class PersistedSegmentMetadata(BaseModel):
    """Only this redacted metadata shape may be written to the evidence registry."""

    redacted_text: str
    segment_sequence: int
    language: SegmentLanguage
    source_type: SegmentSourceType
    pending_sensitive: str | None = None
    entities: list[ExtractedEntity] = Field(default_factory=list)

