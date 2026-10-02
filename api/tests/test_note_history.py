import pytest
from fastapi.testclient import TestClient
from typing import Dict


class TestNoteHistory:
    def test_create_note_creates_history(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "hist-org", "name": "History Org"
        }, headers=auth_headers)
        r = client.post("/api/v1/notas/", json={
            "id": "hist-note-1", "citizen_name": "History Test",
            "text": "Test", "organization_id": "hist-org",
        }, headers=auth_headers)
        assert r.status_code == 201
        note_id = r.json()["id"]

        r_hist = client.get(f"/api/v1/notas/{note_id}/history", headers=auth_headers)
        assert r_hist.status_code == 200
        data = r_hist.json()
        assert len(data) >= 1
        assert data[0]["status"] == "received"

    def test_patch_status_creates_history(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "hist-org2", "name": "History Org 2"
        }, headers=auth_headers)
        r = client.post("/api/v1/notas/", json={
            "id": "hist-note-2", "citizen_name": "History Test 2",
            "text": "Test", "organization_id": "hist-org2",
        }, headers=auth_headers)
        assert r.status_code == 201
        note_id = r.json()["id"]

        r_patch = client.patch(f"/api/v1/notas/{note_id}", json={
            "status": "in_presidency"
        }, headers=auth_headers)
        assert r_patch.status_code == 200

        r_hist = client.get(f"/api/v1/notas/{note_id}/history", headers=auth_headers)
        data = r_hist.json()
        statuses = [h["status"] for h in data]
        assert "received" in statuses
        assert "in_presidency" in statuses

    def test_invalid_transition_rejected(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "hist-org3", "name": "History Org 3"
        }, headers=auth_headers)
        r = client.post("/api/v1/notas/", json={
            "id": "hist-note-3", "citizen_name": "History Test 3",
            "text": "Test", "organization_id": "hist-org3",
        }, headers=auth_headers)
        assert r.status_code == 201
        note_id = r.json()["id"]

        r_bad = client.patch(f"/api/v1/notas/{note_id}", json={
            "status": "in_voting"
        }, headers=auth_headers)
        assert r_bad.status_code == 400

    def test_tracking_includes_timeline(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "hist-org4", "name": "History Org 4"
        }, headers=auth_headers)
        r = client.post("/api/v1/notas/", json={
            "id": "hist-note-4", "citizen_name": "Timeline Test",
            "text": "Test", "organization_id": "hist-org4",
            "tracking_number": "NOTA-2026-0900",
        }, headers=auth_headers)
        assert r.status_code == 201

        client.patch("/api/v1/notas/hist-note-4", json={
            "status": "in_presidency"
        }, headers=auth_headers)

        r_track = client.get("/api/v1/notas/tracking/NOTA-2026-0900")
        assert r_track.status_code == 200
        data = r_track.json()
        assert "timeline" in data
        assert len(data["timeline"]) >= 2
        assert {"status", "changed_at"} <= set(data["timeline"][0].keys())

    def test_tracking_timeline_excludes_private_fields(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "hist-org5", "name": "History Org 5"
        }, headers=auth_headers)
        client.post("/api/v1/notas/", json={
            "id": "hist-note-5", "citizen_name": "Privacy Timeline",
            "text": "Test", "organization_id": "hist-org5",
            "tracking_number": "NOTA-2026-0901",
            "citizen_document": "DNI123",
            "citizen_phone": "555-0100",
            "internal_notes": "SECRET",
            "delivered_by_name": "Courier",
        }, headers=auth_headers)

        r = client.get("/api/v1/notas/tracking/NOTA-2026-0901")
        assert r.status_code == 200
        data = r.json()
        assert "citizen_document" not in data
        assert "citizen_phone" not in data
        assert "internal_notes" not in data
        assert "delivered_by_name" not in data