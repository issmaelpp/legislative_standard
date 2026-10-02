import pytest
from fastapi.testclient import TestClient
from typing import Dict


def _create_org(client: TestClient, headers: Dict[str, str]) -> dict:
    r = client.post("/api/v1/organizations/", json={
        "id": "test-org-cn", "name": "Test Org CitizenNotes"
    }, headers=headers)
    assert r.status_code == 201
    return r.json()


def _create_person(client: TestClient, headers: Dict[str, str]) -> dict:
    r = client.post("/api/v1/people/", json={
        "id": "test-person-cn", "name": "Test Person"
    }, headers=headers)
    assert r.status_code == 201
    return r.json()


def test_create_citizen_note(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    payload = {
        "id": "test-note-create",
        "citizen_name": "Test Citizen",
        "text": "Test text for note",
        "organization_id": "test-org-cn",
    }
    r = client.post("/api/v1/notas/", json=payload, headers=auth_headers)
    assert r.status_code == 201
    data = r.json()
    assert data["citizen_name"] == "Test Citizen"
    assert data["tracking_number"].startswith("NOTA-2026-")
    assert data["status"] == "received"


def test_tracking_number_format(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "citizen_name": "Format Test", "text": "Testing format",
        "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r.status_code == 201
    tn = r.json()["tracking_number"]
    import re
    assert re.match(r"^NOTA-\d{4}-\d{4}$", tn), f"Bad format: {tn}"


def test_tracking_number_sequence(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r1 = client.post("/api/v1/notas/", json={
        "citizen_name": "Seq 1", "text": "First", "organization_id": "test-org-cn"
    }, headers=auth_headers)
    r2 = client.post("/api/v1/notas/", json={
        "citizen_name": "Seq 2", "text": "Second", "organization_id": "test-org-cn"
    }, headers=auth_headers)
    assert r1.status_code == 201
    assert r2.status_code == 201
    tn1 = r1.json()["tracking_number"]
    tn2 = r2.json()["tracking_number"]
    num1 = int(tn1.split("-")[-1])
    num2 = int(tn2.split("-")[-1])
    assert num2 > num1


def test_tracking_number_unique(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    payload = {
        "id": "test-note-dup",
        "citizen_name": "Unique Test", "text": "Dupe test",
        "tracking_number": "NOTA-2026-9999", "organization_id": "test-org-cn",
    }
    r1 = client.post("/api/v1/notas/", json=payload, headers=auth_headers)
    assert r1.status_code == 201
    r2 = client.post("/api/v1/notas/", json={
        "id": "test-note-dup2",
        "citizen_name": "Unique Test 2", "text": "Dupe test 2",
        "tracking_number": "NOTA-2026-9999", "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r2.status_code >= 400


def test_read_citizen_note(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-read", "citizen_name": "Read Test",
        "text": "Read text", "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r.status_code == 201
    note_id = r.json()["id"]
    r2 = client.get(f"/api/v1/notas/{note_id}", headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["citizen_name"] == "Read Test"


def test_update_citizen_note(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-update", "citizen_name": "Update Test",
        "text": "Original text", "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r.status_code == 201
    note_id = r.json()["id"]
    tn = r.json()["tracking_number"]
    r2 = client.put(f"/api/v1/notas/{note_id}", json={
        "citizen_name": "Updated Name", "text": "Updated text",
        "organization_id": "test-org-cn", "tracking_number": tn,
    }, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["citizen_name"] == "Updated Name"
    assert r2.json()["text"] == "Updated text"


def test_patch_status_change(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-patch", "citizen_name": "Patch Test",
        "text": "Patch text", "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r.status_code == 201
    note_id = r.json()["id"]
    r2 = client.patch(f"/api/v1/notas/{note_id}", json={
        "status": "in_presidency"
    }, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["status"] == "in_presidency"


def test_filter_by_status(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-f1", "citizen_name": "Filter 1", "text": "A",
        "organization_id": "test-org-cn", "status": "received",
    }, headers=auth_headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-f2", "citizen_name": "Filter 2", "text": "B",
        "organization_id": "test-org-cn", "status": "in_committee",
    }, headers=auth_headers)
    r = client.get("/api/v1/notas/?status=received", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    statuses = [n["status"] for n in data]
    assert all(s == "received" for s in statuses)


def test_filter_by_urgency(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-urg1", "citizen_name": "Urgent", "text": "U",
        "organization_id": "test-org-cn", "is_urgent": True,
    }, headers=auth_headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-urg2", "citizen_name": "Normal", "text": "N",
        "organization_id": "test-org-cn", "is_urgent": False,
    }, headers=auth_headers)
    r = client.get("/api/v1/notas/?is_urgent=true", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
    assert all(n["is_urgent"] for n in data)


def test_public_tracking_endpoint_no_auth(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-track", "citizen_name": "Track Test",
        "text": "Public", "organization_id": "test-org-cn",
        "tracking_number": "NOTA-2026-0050",
    }, headers=auth_headers)
    assert r.status_code == 201
    r2 = client.get("/api/v1/notas/tracking/NOTA-2026-0050")
    assert r2.status_code == 200
    assert r2.json()["tracking_number"] == "NOTA-2026-0050"


def test_public_tracking_does_not_expose_private_data(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    client.post("/api/v1/notas/", json={
        "id": "test-note-priv", "citizen_name": "Private Test",
        "text": "Private data check", "organization_id": "test-org-cn",
        "tracking_number": "NOTA-2026-0060",
        "internal_notes": "SECRET", "citizen_phone": "123456",
        "citizen_document": "DNI123",
    }, headers=auth_headers)
    r = client.get("/api/v1/notas/tracking/NOTA-2026-0060")
    assert r.status_code == 200
    data = r.json()
    assert "internal_notes" not in data
    assert "citizen_phone" not in data
    assert "citizen_document" not in data


def test_tracking_not_found(client: TestClient):
    r = client.get("/api/v1/notas/tracking/NOTA-9999-9999")
    assert r.status_code == 404


def test_create_requires_auth(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    client.cookies.clear()
    r = client.post("/api/v1/notas/", json={
        "citizen_name": "NoAuth", "text": "Should fail",
        "organization_id": "test-org-cn",
    })
    assert r.status_code in (401, 403)


def test_link_to_motion(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r_motion = client.post("/api/v1/motions/", json={
        "id": "test-motion-link", "text": "Test motion",
        "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r_motion.status_code == 201
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-link", "citizen_name": "Link Test",
        "text": "Linked to motion", "organization_id": "test-org-cn",
        "motion_id": "test-motion-link",
    }, headers=auth_headers)
    assert r.status_code == 201
    assert r.json()["motion_id"] == "test-motion-link"


def test_invalid_status_rejected(client: TestClient, auth_headers: Dict[str, str]):
    _create_org(client, auth_headers)
    r = client.post("/api/v1/notas/", json={
        "id": "test-note-422", "citizen_name": "Invalid Status",
        "text": "Bad", "organization_id": "test-org-cn",
    }, headers=auth_headers)
    assert r.status_code == 201
    note_id = r.json()["id"]
    r2 = client.patch(f"/api/v1/notas/{note_id}", json={
        "status": "invalid_status_xyz"
    }, headers=auth_headers)
    assert r2.status_code == 422
