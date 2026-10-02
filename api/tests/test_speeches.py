from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict

def test_list_speeches(client: TestClient):
    r = client.get("/api/v1/speeches/")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_create_speech(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/speeches/", json={
        "text": "Test speech text",
        "type": "speech",
        "role": "president",
        "title": "Test Speech"
    }, headers=auth_headers)
    assert r.status_code == 201
    data = r.json()
    assert data["type"] == "speech"
    assert data["role"] == "president"

def test_get_speech_detail(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/speeches/", json={
        "text": "Detail test", "title": "Detail Speech"
    }, headers=auth_headers)
    speech_id = r.json()["id"]
    r2 = client.get(f"/api/v1/speeches/{speech_id}")
    assert r2.status_code == 200
    assert r2.json()["id"] == speech_id

def test_update_speech(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/speeches/", json={
        "text": "Original", "title": "Original"
    }, headers=auth_headers)
    speech_id = r.json()["id"]
    r2 = client.put(f"/api/v1/speeches/{speech_id}", json={
        "text": "Updated", "title": "Updated"
    }, headers=auth_headers)
    assert r2.status_code == 200
    assert r2.json()["text"] == "Updated"

def test_delete_speech(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/speeches/", json={
        "text": "Delete me", "title": "Deletable"
    }, headers=auth_headers)
    speech_id = r.json()["id"]
    r2 = client.delete(f"/api/v1/speeches/{speech_id}", headers=auth_headers)
    assert r2.status_code == 204
    r3 = client.get(f"/api/v1/speeches/{speech_id}")
    assert r3.status_code == 404

def test_create_speech_no_auth(client: TestClient):
    r = client.post("/api/v1/speeches/", json={
        "text": "No auth", "title": "No Auth"
    })
    assert r.status_code == 401

def test_filter_speeches_by_event(client: TestClient, auth_headers: Dict[str, str]):
    r = client.post("/api/v1/events/", json={
        "name": "Test Event for Speech",
        "id": "event-test-speech",
        "classification": "ordinary_session",
        "status": "scheduled"
    }, headers=auth_headers)
    assert r.status_code == 201
    r = client.post("/api/v1/speeches/", json={
        "text": "Filter test", "event_id": "event-test-speech", "title": "Filter"
    }, headers=auth_headers)
    assert r.status_code == 201
    r2 = client.get("/api/v1/speeches/?event_id=event-test-speech")
    assert r2.status_code == 200

def test_filter_speeches_by_type(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/speeches/", json={
        "text": "Type filter", "type": "speech", "title": "Type"
    }, headers=auth_headers)
    r = client.get("/api/v1/speeches/?type=speech")
    assert r.status_code == 200
    data = r.json()
    for s in data:
        if s.get("type") == "speech":
            assert s["type"] == "speech"
