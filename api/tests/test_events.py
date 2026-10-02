from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict


def test_create_event_success(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Sesion Ordinaria N 45",
        "classification": "ordinary_session",
        "start_date": "2024-06-15T10:00:00",
        "status": "scheduled",
        "location": "Recinto de la Camara"
    }
    response = client.post("/api/v1/events/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Sesion Ordinaria N 45"
    assert data["classification"] == "ordinary_session"


def test_create_event_with_organization(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={
        "name": "Camara de Senadores",
        "id": "org-senado-event"
    }, headers=auth_headers)

    payload = {
        "name": "Sesion de Comision",
        "organization_id": "org-senado-event",
        "classification": "committee_of_the_whole"
    }
    response = client.post("/api/v1/events/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["organization_id"] == "org-senado-event"


def test_create_event_with_parent(client: TestClient, auth_headers: Dict[str, str]):
    parent_res = client.post("/api/v1/events/", json={
        "name": "Sesion Principal",
        "id": "event-parent-test"
    }, headers=auth_headers)
    assert parent_res.status_code == 201

    payload = {
        "name": "Comision dentro de sesion",
        "parent_id": "event-parent-test"
    }
    response = client.post("/api/v1/events/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["parent_id"] == "event-parent-test"


def test_create_event_invalid_organization(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Evento test",
        "organization_id": "non-existent-org"
    }
    response = client.post("/api/v1/events/", json=payload, headers=auth_headers)
    assert response.status_code == 400


def test_create_event_invalid_parent(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Evento test",
        "parent_id": "non-existent-event"
    }
    response = client.post("/api/v1/events/", json=payload, headers=auth_headers)
    assert response.status_code == 400


def test_list_events_with_filters(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org 1", "id": "org-ev-1"}, headers=auth_headers)
    client.post("/api/v1/organizations/", json={"name": "Org 2", "id": "org-ev-2"}, headers=auth_headers)

    client.post("/api/v1/events/", json={
        "name": "Evento Confirmado",
        "organization_id": "org-ev-1",
        "status": "scheduled"
    }, headers=auth_headers)
    client.post("/api/v1/events/", json={
        "name": "Evento Cancelado",
        "organization_id": "org-ev-1",
        "status": "cancelled"
    }, headers=auth_headers)
    client.post("/api/v1/events/", json={
        "name": "Otro Evento",
        "organization_id": "org-ev-2",
        "status": "scheduled"
    }, headers=auth_headers)

    response = client.get("/api/v1/events/?organization_id=org-ev-1")
    assert len(response.json()) == 2

    response = client.get("/api/v1/events/?status=scheduled")
    events = response.json()
    assert len(events) == 2
    for ev in events:
        assert ev["status"] == "scheduled"


def test_update_event(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/events/", json={
        "name": "Evento Original",
        "id": "event-update-test"
    }, headers=auth_headers)

    response = client.patch("/api/v1/events/event-update-test", json={
        "name": "Evento Actualizado",
        "status": "finished"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Evento Actualizado"
    assert response.json()["status"] == "finished"


def test_delete_event(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/events/", json={
        "name": "Evento a eliminar",
        "id": "event-delete-test"
    }, headers=auth_headers)

    response = client.delete("/api/v1/events/event-delete-test", headers=auth_headers)
    assert response.status_code == 204

    get_res = client.get("/api/v1/events/event-delete-test")
    assert get_res.status_code == 404
