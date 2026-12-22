"""Pure text/transcript extraction service."""

from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid5

from backend.app.extraction.contracts import (
    ExtractionResult,
    ExtractionStatus,
    PersistedSegmentMetadata,
    SequenceDisposition,
    TextSegment,
)
from backend.app.extraction.entities import extract_entities
from backend.app.extraction.redaction import find_pending_sensitive, redact, redact_pending
from backend.app.extraction.sequence import classify_sequence


class ExtractionService:
    """Redact first, then extract conservative entities from the redacted text."""

    def process_segment(
        self,
        segment: TextSegment,
        known_sequences: set[int] | frozenset[int],
        pending_sensitive: str | None = None,
    ) -> ExtractionResult:
        disposition = classify_sequence(segment.segment_sequence, known_sequences)
        redacted_text = redact(segment.text)
        if pending_sensitive and disposition is SequenceDisposition.ACCEPTED:
            redacted_text = redact_pending(redacted_text, pending_sensitive)
        entities = extract_entities(redacted_text)
        next_pending_sensitive = find_pending_sensitive(segment.text)
        limitations = [
            "Rule matches are syntactic and do not verify ownership, legitimacy or fraud.",
            "Numbers spoken as words, obfuscated spellings and unseen provider formats may not match.",
        ]
        if disposition is not SequenceDisposition.ACCEPTED:
            return ExtractionResult(
                status=ExtractionStatus.ERROR,
                score=0.0,
                confidence=0.0,
                incident_id=segment.incident_id,
                session_id=segment.session_id,
                segment_sequence=segment.segment_sequence,
                language=segment.language,
                source_type=segment.source_type,
                sequence_disposition=disposition,
                pending_sensitive=next_pending_sensitive,
                redacted_text=redacted_text,
                entities=[],
                limitations=limitations
                + [f"Segment sequence was {disposition.value.lower()} and was not persisted."],
                processed_at=datetime.now(timezone.utc),
            )
        status = ExtractionStatus.OK if entities else ExtractionStatus.ABSTAIN
        if not entities:
            limitations.append("No supported entity rule matched; this is not a safety determination.")
        return ExtractionResult(
            status=status,
            score=1.0 if entities else 0.0,
            confidence=1.0 if entities else 0.0,
            incident_id=segment.incident_id,
            session_id=segment.session_id,
            segment_sequence=segment.segment_sequence,
            language=segment.language,
            source_type=segment.source_type,
            sequence_disposition=disposition,
            pending_sensitive=next_pending_sensitive,
            redacted_text=redacted_text,
            entities=entities,
            limitations=limitations,
            processed_at=datetime.now(timezone.utc),
        )

    @staticmethod
    def evidence_id(segment: TextSegment) -> str:
        return str(
            uuid5(
                NAMESPACE_URL,
                f"rakshak:segment:{segment.incident_id}:{segment.session_id}:{segment.segment_sequence}",
            )
        )

    @staticmethod
    def persisted_metadata(result: ExtractionResult) -> PersistedSegmentMetadata:
        return PersistedSegmentMetadata(
            redacted_text=result.redacted_text,
            segment_sequence=result.segment_sequence,
            language=result.language,
            source_type=result.source_type,
            pending_sensitive=result.pending_sensitive,
            entities=result.entities,
        )
