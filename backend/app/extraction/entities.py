"""Conservative entity extraction over already-redacted text."""

import re

from backend.app.extraction.contracts import EntityType, ExtractedEntity


_DIGITS = "0-9०-९୦-୯"
_PHONE = re.compile(
    rf"(?<![{_DIGITS}])(?:\+?91[ \t-]*)?[6-9][{_DIGITS}](?:[ \t-]*[{_DIGITS}]){{8}}(?![{_DIGITS}])"
)
_UPI = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{2,}@(?:upi|oksbi|okaxis|okhdfcbank|okicici|ybl|ibl|axl|paytm|apl|sbi|hdfcbank|icici|axisbank)(?![A-Za-z0-9-])",
    re.IGNORECASE,
)
_URL = re.compile(r"(?<!\S)(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
_MONEY = re.compile(
    rf"(?<!\w)(?:₹|rs\.?|inr|रु|रुपये|ରୁ|ଟଙ୍କା|rupees?)\s*[{_DIGITS}][{_DIGITS},]*(?:\.[0-9]{{1,2}})?",
    re.IGNORECASE,
)


def _entity(entity_type: EntityType, value: str, start: int, end: int) -> ExtractedEntity:
    # 1.0 means the deterministic syntax rule matched, not that the entity is verified.
    return ExtractedEntity(
        entity_type=entity_type,
        value=value,
        start=start,
        end=end,
        confidence=1.0,
    )


def _find(pattern: re.Pattern[str], text: str, entity_type: EntityType) -> list[ExtractedEntity]:
    return [_entity(entity_type, match.group(0), match.start(), match.end()) for match in pattern.finditer(text)]


def _find_urls(text: str) -> list[ExtractedEntity]:
    entities: list[ExtractedEntity] = []
    for match in _URL.finditer(text):
        value = match.group(0).rstrip(".,;:!?)]}")
        entities.append(_entity(EntityType.URL, value, match.start(), match.start() + len(value)))
    return entities


def extract_entities(text: str) -> list[ExtractedEntity]:
    """Extract conservative entities with offsets into the supplied redacted text."""

    entities = (
        _find(_PHONE, text, EntityType.PHONE_NUMBER)
        + _find(_UPI, text, EntityType.UPI_ID)
        + _find_urls(text)
        + _find(_MONEY, text, EntityType.MONEY_AMOUNT)
    )
    return sorted(entities, key=lambda entity: (entity.start, entity.end, entity.entity_type))
