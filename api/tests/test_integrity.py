import pytest
from fastapi.testclient import TestClient
from typing import Dict


def _setup_minutes(client: TestClient, auth_headers: Dict[str, str]) -> dict:
    client.post("/api/v1/organizations/", json={
        "id": "test-org-f5", "name": "Org F5"
    }, headers=auth_headers)
    client.post("/api/v1/people/", json={
        "id": "test-person-f5", "name": "Person F5"
    }, headers=auth_headers)
    r_event = client.post("/api/v1/events/", json={
        "id": "test-event-f5", "name": "Session F5",
        "classification": "ordinary_session", "start_date": "2026-06-01",
        "organization_id": "test-org-f5",
    }, headers=auth_headers)
    assert r_event.status_code == 201
    r = client.post("/api/v1/minutes/", json={
        "id": "test-minutes-f5", "event_id": "test-event-f5",
        "text": "Acta de sesion: texto completo del acta de prueba",
        "approval_status": "pending",
        "recorded_by_id": "test-person-f5",
    }, headers=auth_headers)
    assert r.status_code == 201
    return r.json()


class TestIntegrity:
    def test_sha256_hash(self):
        from app.services.integrity import sha256_hex, canonicalize
        h1 = sha256_hex("test")
        h2 = sha256_hex("test")
        assert h1 == h2
        assert len(h1) == 64
        assert sha256_hex("different") != h1

    def test_canonicalize_normalizes(self):
        from app.services.integrity import canonicalize
        c1 = canonicalize("hello\r\nworld")
        c2 = canonicalize("hello\nworld")
        assert c1 == c2


class TestMinutesSignature:
    def test_approve_calculates_hash(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        r = client.patch("/api/v1/minutes/test-minutes-f5", json={
            "approval_status": "approved",
        }, headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["content_hash"] is not None
        assert len(data["content_hash"]) == 64
        assert data["signature_status"] == "unsigned"

    def test_sign_minutes(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        client.patch("/api/v1/minutes/test-minutes-f5", json={
            "approval_status": "approved",
        }, headers=auth_headers)
        r = client.post("/api/v1/minutes/test-minutes-f5/sign", headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["signature_status"] == "signed"
        assert data["signed_by_id"] is not None
        assert data["signed_at"] is not None

    def test_sign_pending_rejected(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        r = client.post("/api/v1/minutes/test-minutes-f5/sign", headers=auth_headers)
        assert r.status_code == 400

    def test_countersign(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        client.patch("/api/v1/minutes/test-minutes-f5", json={
            "approval_status": "approved",
        }, headers=auth_headers)
        client.post("/api/v1/minutes/test-minutes-f5/sign", headers=auth_headers)
        r = client.post("/api/v1/minutes/test-minutes-f5/countersign", headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["signature_status"] == "countersigned"
        assert data["countersigned_at"] is not None

    def test_countersign_without_sign_rejected(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        client.patch("/api/v1/minutes/test-minutes-f5", json={
            "approval_status": "approved",
        }, headers=auth_headers)
        r = client.post("/api/v1/minutes/test-minutes-f5/countersign", headers=auth_headers)
        assert r.status_code == 400

    def test_edit_text_invalidates_signature(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        client.patch("/api/v1/minutes/test-minutes-f5", json={
            "approval_status": "approved",
        }, headers=auth_headers)
        client.post("/api/v1/minutes/test-minutes-f5/sign", headers=auth_headers)
        r = client.put("/api/v1/minutes/test-minutes-f5", json={
            "event_id": "test-event-f5",
            "text": "Texto modificado despues de firma",
            "approval_status": "approved",
        }, headers=auth_headers)
        assert r.status_code == 200
        data = r.json()
        assert data["signature_status"] == "unsigned"
        assert data["signed_by_id"] is None


class TestMinutesVersions:
    def test_version_created_on_edit(self, client: TestClient, auth_headers: Dict[str, str]):
        _setup_minutes(client, auth_headers)
        client.put("/api/v1/minutes/test-minutes-f5", json={
            "event_id": "test-event-f5",
            "text": "Texto actualizado",
            "approval_status": "pending",
        }, headers=auth_headers)
        r = client.get("/api/v1/minutes/test-minutes-f5/versions")
        assert r.status_code == 200
        versions = r.json()
        assert len(versions) >= 1
        assert versions[0]["text"] == "Acta de sesion: texto completo del acta de prueba"


class TestCommunications:
    def test_create_communication(self, client: TestClient, auth_headers: Dict[str, str]):
        r = client.post("/api/v1/communications/", json={
            "comm_type": "other",
            "content": "Test communication content",
            "recipient": "Legal y Tecnica - DEM",
        }, headers=auth_headers)
        assert r.status_code == 201
        data = r.json()
        assert data["comm_type"] == "other"
        assert data["status"] == "draft"
        assert data["identifier"] is not None

    def test_mark_sent(self, client: TestClient, auth_headers: Dict[str, str]):
        r = client.post("/api/v1/communications/", json={
            "comm_type": "other", "content": "Test mark sent",
        }, headers=auth_headers)
        comm_id = r.json()["id"]
        r2 = client.post(f"/api/v1/communications/{comm_id}/mark-sent", headers=auth_headers)
        assert r2.status_code == 200
        assert r2.json()["status"] == "sent"
        assert r2.json()["sent_at"] is not None

    def test_acknowledge_completes_note(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "test-org-com", "name": "Org Com"
        }, headers=auth_headers)
        r_note = client.post("/api/v1/notas/", json={
            "id": "test-note-com", "citizen_name": "Citizen Com",
            "text": "Note for communication test",
            "organization_id": "test-org-com",
            "tracking_number": "NOTA-COM-001",
            "status": "derived_to_dem",
        }, headers=auth_headers)
        assert r_note.status_code == 201

        r_com = client.post("/api/v1/communications/", json={
            "comm_type": "note_derivation",
            "content": "Derivacion de nota",
            "citizen_note_id": "test-note-com",
        }, headers=auth_headers)
        comm_id = r_com.json()["id"]

        client.post(f"/api/v1/communications/{comm_id}/mark-sent", headers=auth_headers)
        r_ack = client.post(f"/api/v1/communications/{comm_id}/acknowledge", headers=auth_headers)
        assert r_ack.status_code == 200
        assert r_ack.json()["status"] == "received"

        r_check = client.get("/api/v1/notas/test-note-com", headers=auth_headers)
        assert r_check.json()["status"] == "completed"

    def test_from_motion_shortcut(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "test-org-com2", "name": "Org Com2"
        }, headers=auth_headers)
        r_mot = client.post("/api/v1/motions/", json={
            "id": "test-mot-com", "organization_id": "test-org-com2",
            "text": "Motion for communication", "identifier": "ORD-COM-001",
        }, headers=auth_headers)
        assert r_mot.status_code == 201

        r = client.post("/api/v1/communications/from-motion/test-mot-com", headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["comm_type"] == "ordinance_transmission"

    def test_list_with_filters(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/communications/", json={
            "comm_type": "other", "content": "Filtered",
            "status": "draft",
        }, headers=auth_headers)
        r = client.get("/api/v1/communications/?status=draft")
        assert r.status_code == 200
        items = r.json()
        assert all(c["status"] == "draft" for c in items)


class TestStreaming:
    def test_event_has_stream_fields(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "test-org-stream", "name": "Org Stream"
        }, headers=auth_headers)
        r = client.post("/api/v1/events/", json={
            "id": "test-event-stream", "name": "Stream Test",
            "classification": "ordinary_session", "start_date": "2026-07-01",
            "organization_id": "test-org-stream",
            "stream_url": "https://youtube.com/watch?v=abc123",
            "recording_url": "https://youtube.com/watch?v=rec456",
        }, headers=auth_headers)
        assert r.status_code == 201
        data = r.json()
        assert data["stream_url"] == "https://youtube.com/watch?v=abc123"
        assert data["recording_url"] == "https://youtube.com/watch?v=rec456"
