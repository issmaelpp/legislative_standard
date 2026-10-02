from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict

def test_create_organization(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Congreso",
        "classification": "legislature"
    }
    response = client.post("/api/v1/organizations/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Congreso"
    assert "id" in data

def test_create_organization_invalid_parent(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Cámara de Senadores",
        "parent_id": "non-existent-org"
    }
    response = client.post("/api/v1/organizations/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]

def test_create_organization_invalid_area(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "name": "Consejo Municipal",
        "area_id": "non-existent-area"
    }
    response = client.post("/api/v1/organizations/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]
