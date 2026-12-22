"""Explicit segment sequence validation."""

from collections.abc import Iterable

from backend.app.extraction.contracts import SequenceDisposition


def classify_sequence(
    segment_sequence: int, known_sequences: Iterable[int]
) -> SequenceDisposition:
    """Accept only the next contiguous segment and classify replay/gap cases."""

    known = set(known_sequences)
    if segment_sequence in known:
        return SequenceDisposition.DUPLICATE
    expected = max(known, default=0) + 1
    if segment_sequence != expected:
        return SequenceDisposition.OUT_OF_ORDER
    return SequenceDisposition.ACCEPTED
