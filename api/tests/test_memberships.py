from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict

def test_create_membership_success(client: TestClient, auth_headers: Dict[str, str]):
    p_res = client.post("/api/v1/people/", json={"name": "Alvaro Diaz", "id": "person-alvaro"}, headers=auth_headers)
    assert p_res.status_code == 201

    o_res = client.post("/api/v1/organizations/", json={"name": "Senado de la Nacion", "id": "org-senado"}, headers=auth_headers)
    assert o_res.status_code == 201

    payload = {
        "person_id": "person-alvaro",
        "organization_id": "org-senado",
        "role": "member",
        "start_date": "2023-12-10"
    }
    response = client.post("/api/v1/memberships/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["person_id"] == "person-alvaro"
    assert data["organization_id"] == "org-senado"
    assert data["role"] == "member"

def test_create_membership_invalid_person(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Senado", "id": "org-senado"}, headers=auth_headers)

    payload = {
        "person_id": "non-existent-person",
        "organization_id": "org-senado",
        "role": "member"
    }
    response = client.post("/api/v1/memberships/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "Person with ID 'non-existent-person' does not exist" in response.json()["detail"]

def test_create_membership_invalid_organization(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/people/", json={"name": "Alvaro", "id": "person-alvaro"}, headers=auth_headers)

    payload = {
        "person_id": "person-alvaro",
        "organization_id": "non-existent-org",
        "role": "member"
    }
    response = client.post("/api/v1/memberships/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "Organization with ID 'non-existent-org' does not exist" in response.json()["detail"]
