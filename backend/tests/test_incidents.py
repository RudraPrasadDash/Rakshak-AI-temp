"""Integration tests for Phase 2 incident persistence and APIs."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.main import create_app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    app = create_app(
        Settings(environment="test", database_url="sqlite+pysqlite:///:memory:")
    )
    with TestClient(app) as test_client:
        yield test_client


def create_incident(client: TestClient, incident_type: str = "SUSPICIOUS_CALL") -> dict:
    response = client.post(
        "/api/v1/incidents",
        json={"incident_type": incident_type, "metadata": {"channel": "test"}},
    )
    assert response.status_code == 201
    return response.json()


def test_incident_creation_retrieval_and_history(client: TestClient) -> None:
    created = create_incident(client)

    retrieved = client.get(f"/api/v1/incidents/{created['incident_id']}")
    history = client.get("/api/v1/incidents")

    assert retrieved.status_code == 200
    assert retrieved.json()["incident_id"] == created["incident_id"]
    assert retrieved.json()["status"] == "OPEN"
    assert retrieved.json()["risk_level"] == "INSUFFICIENT_EVIDENCE"
    assert retrieved.json()["version"] == 1
    assert history.status_code == 200
    assert len(history.json()) == 1


def test_incident_update_and_invalid_state_transition(client: TestClient) -> None:
    incident = create_incident(client)

    updated = client.patch(
        f"/api/v1/incidents/{incident['incident_id']}",
        json={
            "expected_version": 1,
            "status": "ANALYZING",
            "risk_level": "MEDIUM",
        },
    )
    invalid = client.patch(
        f"/api/v1/incidents/{incident['incident_id']}",
        json={"expected_version": 2, "status": "OPEN"},
    )

    assert updated.status_code == 200
    assert updated.json()["version"] == 2
    assert updated.json()["status"] == "ANALYZING"
    assert invalid.status_code == 409
    assert invalid.json()["error"]["code"] == "INVALID_STATE_TRANSITION"


def test_stale_incident_update_returns_concurrency_conflict(client: TestClient) -> None:
    incident = create_incident(client)
    first = client.patch(
        f"/api/v1/incidents/{incident['incident_id']}",
        json={"expected_version": 1, "status": "ANALYZING"},
    )
    stale = client.patch(
        f"/api/v1/incidents/{incident['incident_id']}",
        json={"expected_version": 1, "status": "HIGH_RISK"},
    )

    assert first.status_code == 200
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "INCIDENT_VERSION_CONFLICT"


def test_session_creation_retrieval_update_and_close(client: TestClient) -> None:
    incident = create_incident(client)
    incident_id = incident["incident_id"]

    created = client.post(f"/api/v1/incidents/{incident_id}/sessions", json={})
    session_id = created.json()["session_id"]
    retrieved = client.get(f"/api/v1/incidents/{incident_id}/sessions/{session_id}")
    updated = client.patch(
        f"/api/v1/incidents/{incident_id}/sessions/{session_id}",
        json={"expected_version": 1, "metadata": {"source": "test"}},
    )
    closed = client.post(
        f"/api/v1/incidents/{incident_id}/sessions/{session_id}/close",
        json={"expected_version": 2},
    )

    assert created.status_code == 201
    assert retrieved.status_code == 200
    assert retrieved.json()["incident_id"] == incident_id
    assert updated.status_code == 200
    assert updated.json()["version"] == 2
    assert closed.status_code == 200
    assert closed.json()["status"] == "CLOSED"
    assert closed.json()["version"] == 3


def test_evidence_registration_and_association(client: TestClient) -> None:
    incident = create_incident(client)
    incident_id = incident["incident_id"]
    session = client.post(f"/api/v1/incidents/{incident_id}/sessions", json={}).json()

    registered = client.post(
        f"/api/v1/incidents/{incident_id}/evidence",
        json={
            "evidence_id": "evidence-test-1",
            "session_id": session["session_id"],
            "evidence_type": "PHONE_NUMBER",
            "source": "user_submission",
            "metadata": {"redacted": True},
        },
    )
    evidence = client.get(f"/api/v1/incidents/{incident_id}/evidence")
    retrieved = client.get(f"/api/v1/incidents/{incident_id}")

    assert registered.status_code == 201
    assert registered.json()["session_id"] == session["session_id"]
    assert evidence.status_code == 200
    assert evidence.json()[0]["evidence_id"] == "evidence-test-1"
    assert retrieved.json()["evidence_ids"] == ["evidence-test-1"]


def test_duplicate_and_invalid_evidence_identifiers(client: TestClient) -> None:
    incident = create_incident(client)
    endpoint = f"/api/v1/incidents/{incident['incident_id']}/evidence"
    payload = {
        "evidence_id": "duplicate-id",
        "evidence_type": "TEXT",
        "source": "test",
    }

    first = client.post(endpoint, json=payload)
    duplicate = client.post(endpoint, json=payload)
    invalid = client.post(
        endpoint,
        json={"evidence_id": "", "evidence_type": "TEXT", "source": "test"},
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "EVIDENCE_ALREADY_EXISTS"
    assert invalid.status_code == 422


def test_missing_incident_and_mismatched_session_are_rejected(client: TestClient) -> None:
    missing = client.get("/api/v1/incidents/missing-incident")
    evidence = client.post(
        "/api/v1/incidents/missing-incident/evidence",
        json={"evidence_type": "TEXT", "source": "test"},
    )
    first = create_incident(client)
    second = create_incident(client, "PHISHING")
    session = client.post(
        f"/api/v1/incidents/{first['incident_id']}/sessions", json={}
    ).json()
    mismatched = client.get(
        f"/api/v1/incidents/{second['incident_id']}/sessions/{session['session_id']}"
    )

    assert missing.status_code == 404
    assert evidence.status_code == 404
    assert mismatched.status_code == 409
    assert mismatched.json()["error"]["code"] == "SESSION_INCIDENT_MISMATCH"


def test_database_persistence_across_application_instances(tmp_path) -> None:
    database_url = f"sqlite+pysqlite:///{tmp_path / 'incidents.db'}"
    settings = Settings(environment="test", database_url=database_url)
    first_client = TestClient(create_app(settings))
    created = create_incident(first_client)
    first_client.close()

    second_client = TestClient(create_app(settings))
    retrieved = second_client.get(f"/api/v1/incidents/{created['incident_id']}")
    second_client.close()

    assert retrieved.status_code == 200
    assert retrieved.json()["incident_id"] == created["incident_id"]


def test_incident_closure_and_closed_state_is_terminal(client: TestClient) -> None:
    incident = create_incident(client)
    incident_id = incident["incident_id"]

    closed = client.post(
        f"/api/v1/incidents/{incident_id}/close", json={"expected_version": 1}
    )
    reopened = client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"expected_version": 2, "status": "OPEN"},
    )

    assert closed.status_code == 200
    assert closed.json()["status"] == "CLOSED"
    assert reopened.status_code == 409
    assert reopened.json()["error"]["code"] == "INVALID_STATE_TRANSITION"
