from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict

def test_create_person(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Juan Perez",
        "gender": "male",
        "birth_date": "1980-05-20",
        "email": "juan.perez@example.com",
        "contact_details": [
            {"type": "phone", "value": "12345678", "label": "Personal"}
        ]
    }
    response = client.post("/api/v1/people/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Juan Perez"
    assert data["email"] == "juan.perez@example.com"
    assert "id" in data
    assert data["contact_details"][0]["value"] == "12345678"

def test_create_person_missing_name(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "gender": "male"
    }
    response = client.post("/api/v1/people/", json=payload, headers=auth_headers)
    assert response.status_code == 422

def test_get_person(client: TestClient, auth_headers: Dict[str, str]):
    payload = {"name": "Maria Lopez", "id": "person-maria"}
    create_res = client.post("/api/v1/people/", json=payload, headers=auth_headers)
    assert create_res.status_code == 201

    response = client.get("/api/v1/people/person-maria")
    assert response.status_code == 200
    assert response.json()["name"] == "Maria Lopez"

def test_get_person_not_found(client: TestClient):
    response = client.get("/api/v1/people/non-existent")
    assert response.status_code == 404

def test_list_people(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/people/", json={"name": "A"}, headers=auth_headers)
    client.post("/api/v1/people/", json={"name": "B"}, headers=auth_headers)

    response = client.get("/api/v1/people/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2

def test_update_person(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/people/", json={"name": "Old Name", "id": "person-update"}, headers=auth_headers)

    response = client.put("/api/v1/people/person-update", json={"name": "New Name"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"

def test_delete_person(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/people/", json={"name": "Delete Me", "id": "person-delete"}, headers=auth_headers)

    response = client.delete("/api/v1/people/person-delete", headers=auth_headers)
    assert response.status_code == 204

    get_res = client.get("/api/v1/people/person-delete")
    assert get_res.status_code == 404
