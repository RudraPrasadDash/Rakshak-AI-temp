"""Synthetic tests for redaction, entity extraction and segment persistence."""

from collections.abc import Generator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app.core.config import Settings
from backend.app.extraction.contracts import (
    ExtractionStatus,
    SequenceDisposition,
    TextSegment,
)
from backend.app.extraction.entities import extract_entities
from backend.app.extraction.redaction import redact
from backend.app.extraction.service import ExtractionService
from backend.app.main import create_app
from backend.app.incident.models import Evidence


@pytest.mark.parametrize(
    ("text", "marker", "secret"),
    [
        ("OTP: 12 34 56", "[REDACTED_OTP]", "12 34 56"),
        ("ओटीपी: १२-३४-५६", "[REDACTED_OTP]", "१२-३४-५६"),
        ("ଓଟିପି: ୧୨-୩୪-୫୬", "[REDACTED_OTP]", "୧୨-୩୪-୫୬"),
        ("ek baar ka password: 12-34-56", "[REDACTED_OTP]", "12-34-56"),
        ("PIN: 1 2 3 4", "[REDACTED_PIN]", "1 2 3 4"),
        ("पिन नंबर: १-२-३-४", "[REDACTED_PIN]", "१-२-३-४"),
        ("ପିନ୍ ନମ୍ବର: ୧ ୨ ୩ ୪", "[REDACTED_PIN]", "୧ ୨ ୩ ୪"),
        ("upi pin: 1-2-3-4", "[REDACTED_PIN]", "1-2-3-4"),
        ("password: secret-123", "[REDACTED_PASSWORD]", "secret-123"),
        ("पासवर्ड: गुप्त123", "[REDACTED_PASSWORD]", "गुप्त123"),
        ("ପାସୱାର୍ଡ: ଗୁପ୍ତ123", "[REDACTED_PASSWORD]", "ଗୁପ୍ତ123"),
        ("gopniya password: secret123", "[REDACTED_PASSWORD]", "secret123"),
        ("Aadhaar: 1234 5678 9012", "[REDACTED_AADHAAR]", "1234 5678 9012"),
        ("आधार नंबर: १२३४-५६७८-९०१२", "[REDACTED_AADHAAR]", "१२३४-५६७८-९०१२"),
        ("ଆଧାର ନମ୍ବର: ୧୨୩୪ ୫୬୭୮ ୯୦୧୨", "[REDACTED_AADHAAR]", "୧୨୩୪ ୫୬୭୮ ୯୦୧୨"),
        ("aadhaar number: 1234-5678-9012", "[REDACTED_AADHAAR]", "1234-5678-9012"),
        ("PAN: ABCDE1234F", "[REDACTED_PAN]", "ABCDE1234F"),
        ("पैन: ABCDE1234F", "[REDACTED_PAN]", "ABCDE1234F"),
        ("ପାନ: ABCDE1234F", "[REDACTED_PAN]", "ABCDE1234F"),
        ("pan card: ABCDE1234F", "[REDACTED_PAN]", "ABCDE1234F"),
        ("bank account number: 1234 5678 9012", "[REDACTED_BANK_ACCOUNT]", "1234 5678 9012"),
        ("बैंक खाता नंबर: १२३४-५६७८-९०१२", "[REDACTED_BANK_ACCOUNT]", "१२३४-५६७८-९०१२"),
        ("ବ୍ୟାଙ୍କ ଖାତା ନମ୍ବର: ୧୨୩୪ ୫୬୭୮ ୯୦୧୨", "[REDACTED_BANK_ACCOUNT]", "୧୨୩୪ ୫୬୭୮ ୯୦୧୨"),
        ("khata number: 1234-5678-9012", "[REDACTED_BANK_ACCOUNT]", "1234-5678-9012"),
    ],
)
def test_multilingual_sensitive_values_are_redacted(
    text: str, marker: str, secret: str
) -> None:
    result = redact(text)

    assert marker in result
    assert secret not in result


def test_redaction_does_not_remove_a_phone_or_upi_identifier() -> None:
    text = "Call +91 98765 43210 or pay raju@okaxis."

    result = redact(text)
    entities = extract_entities(result)

    assert result == text
    assert {entity.entity_type for entity in entities} == {"PHONE_NUMBER", "UPI_ID"}


def test_entity_offsets_are_for_redacted_text_and_email_is_not_upi() -> None:
    text = "Send ₹1,250 to raju@okaxis, see https://example.com, email x@y.example."

    entities = extract_entities(text)
    values = {entity.value: (entity.start, entity.end) for entity in entities}

    assert set(values) == {"₹1,250", "raju@okaxis", "https://example.com"}
    for value, (start, end) in values.items():
        assert text[start:end] == value
    assert all(entity.confidence == 1.0 for entity in entities)


def test_false_positive_phrases_and_non_sensitive_numbers_are_not_redacted() -> None:
    text = "Do not share your OTP. Order 123456 arrived on 2026-12-22 for ₹500."

    result = redact(text)
    entities = extract_entities(result)

    assert result == text
    assert any(entity.value == "₹500" for entity in entities)


def test_sequence_service_explicitly_handles_duplicate_and_out_of_order() -> None:
    service = ExtractionService()
    segment = TextSegment(
        incident_id="incident-1",
        session_id="session-1",
        segment_sequence=3,
        language="en",
        source_type="TEXT",
        text="hello",
    )

    out_of_order = service.process_segment(segment, {1})
    duplicate = service.process_segment(segment.model_copy(update={"segment_sequence": 1}), {1})
    accepted = service.process_segment(segment.model_copy(update={"segment_sequence": 2}), {1})

    assert out_of_order.status == ExtractionStatus.ERROR
    assert out_of_order.sequence_disposition == SequenceDisposition.OUT_OF_ORDER
    assert duplicate.sequence_disposition == SequenceDisposition.DUPLICATE
    assert accepted.sequence_disposition == SequenceDisposition.ACCEPTED


@pytest.fixture
def extraction_client() -> Generator[tuple[TestClient, FastAPI], None, None]:
    app = create_app(
        Settings(environment="test", database_url="sqlite+pysqlite:///:memory:")
    )
    with TestClient(app) as client:
        yield client, app


def _incident_and_session(client: TestClient) -> tuple[str, str]:
    incident = client.post(
        "/api/v1/incidents", json={"incident_type": "SUSPICIOUS_CALL"}
    ).json()
    session = client.post(
        f"/api/v1/incidents/{incident['incident_id']}/sessions", json={}
    ).json()
    return incident["incident_id"], session["session_id"]


def test_segment_endpoint_persists_redacted_text_only(
    extraction_client: tuple[TestClient, FastAPI],
) -> None:
    client, app = extraction_client
    incident_id, session_id = _incident_and_session(client)
    secret = "ABCDE1234F"
    raw_text = f"PAN: {secret}; call +91 98765 43210 and pay raju@okaxis"

    response = client.post(
        f"/api/v1/incidents/{incident_id}/segments",
        json={
            "incident_id": incident_id,
            "session_id": session_id,
            "segment_sequence": 1,
            "language": "en",
            "source_type": "TRANSCRIPT",
            "text": raw_text,
        },
    )
    evidence = client.get(f"/api/v1/incidents/{incident_id}/evidence")
    with app.state.database.session_factory() as db:
        persisted = db.execute(select(Evidence)).scalar_one().evidence_metadata

    assert response.status_code == 201
    assert secret not in response.text
    assert response.json()["redacted_text"] == "[REDACTED_PAN]; call +91 98765 43210 and pay raju@okaxis"
    assert evidence.status_code == 200
    assert secret not in evidence.text
    assert persisted["redacted_text"] == response.json()["redacted_text"]
    assert secret not in str(persisted)


def test_segment_endpoint_rejects_duplicate_and_out_of_order(
    extraction_client: tuple[TestClient, FastAPI],
) -> None:
    client, _ = extraction_client
    incident_id, session_id = _incident_and_session(client)
    payload = {
        "incident_id": incident_id,
        "session_id": session_id,
        "segment_sequence": 1,
        "language": "hi",
        "source_type": "TEXT",
        "text": "नमस्ते",
    }

    first = client.post(f"/api/v1/incidents/{incident_id}/segments", json=payload)
    duplicate = client.post(f"/api/v1/incidents/{incident_id}/segments", json=payload)
    gap = client.post(
        f"/api/v1/incidents/{incident_id}/segments",
        json={**payload, "segment_sequence": 3},
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "DUPLICATE_SEGMENT"
    assert gap.status_code == 409
    assert gap.json()["error"]["code"] == "OUT_OF_ORDER_SEGMENT"


def test_validation_errors_do_not_echo_submitted_text(
    extraction_client: tuple[TestClient, FastAPI], caplog: pytest.LogCaptureFixture
) -> None:
    client, _ = extraction_client
    incident_id, session_id = _incident_and_session(client)
    secret = "secret-never-echoed"

    response = client.post(
        f"/api/v1/incidents/{incident_id}/segments",
        json={
            "incident_id": incident_id,
            "session_id": session_id,
            "segment_sequence": 1,
            "language": "en",
            "source_type": "TEXT",
            "text": secret * 1000,
        },
    )

    assert response.status_code == 422
    assert secret not in response.text
    assert secret not in caplog.text
