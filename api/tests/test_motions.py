from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict


def test_create_motion_success(client: TestClient, auth_headers: Dict[str, str]):
    org_res = client.post("/api/v1/organizations/", json={
        "name": "Camara de Diputados",
        "id": "org-diputados-test"
    }, headers=auth_headers)
    assert org_res.status_code == 201

    payload = {
        "organization_id": "org-diputados-test",
        "text": "Se propone modificar el articulo 5 de la Ley de Educacion Nacional.",
        "classification": "ordinance",
        "requirement": "simple_majority"
    }
    response = client.post("/api/v1/motions/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == payload["text"]
    assert data["organization_id"] == "org-diputados-test"
    assert data["classification"] == "ordinance"


def test_create_motion_with_creator(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Senado", "id": "org-senado-test"}, headers=auth_headers)
    client.post("/api/v1/people/", json={"name": "Dip. Maria Garcia", "id": "person-maria-test"}, headers=auth_headers)

    payload = {
        "organization_id": "org-senado-test",
        "creator_id": "person-maria-test",
        "text": "Mocion de urgencia para tratar el presupuesto.",
        "classification": "resolution"
    }
    response = client.post("/api/v1/motions/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["creator_id"] == "person-maria-test"


def test_create_motion_invalid_organization(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "organization_id": "non-existent-org",
        "text": "Texto de mocion"
    }
    response = client.post("/api/v1/motions/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_create_motion_invalid_creator(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Congreso", "id": "org-congreso"}, headers=auth_headers)

    payload = {
        "organization_id": "org-congreso",
        "creator_id": "non-existent-person",
        "text": "Texto de mocion"
    }
    response = client.post("/api/v1/motions/", json=payload, headers=auth_headers)
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_list_motions_with_filter(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org A", "id": "org-a"}, headers=auth_headers)
    client.post("/api/v1/organizations/", json={"name": "Org B", "id": "org-b"}, headers=auth_headers)

    client.post("/api/v1/motions/", json={
        "organization_id": "org-a",
        "text": "Mocion A",
        "classification": "ordinance"
    }, headers=auth_headers)
    client.post("/api/v1/motions/", json={
        "organization_id": "org-b",
        "text": "Mocion B",
        "classification": "resolution"
    }, headers=auth_headers)

    response = client.get("/api/v1/motions/?organization_id=org-a")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["text"] == "Mocion A"

    response = client.get("/api/v1/motions/?classification=resolution")
    data = response.json()
    assert len(data) == 1
    assert data[0]["text"] == "Mocion B"


def test_update_motion(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org", "id": "org-update"}, headers=auth_headers)
    create_res = client.post("/api/v1/motions/", json={
        "organization_id": "org-update",
        "text": "Mocion original",
        "id": "motion-update-test"
    }, headers=auth_headers)
    assert create_res.status_code == 201

    response = client.put("/api/v1/motions/motion-update-test", json={
        "organization_id": "org-update",
        "text": "Mocion modificada",
        "result": "pass"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["text"] == "Mocion modificada"
    assert response.json()["result"] == "pass"


def test_delete_motion(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org", "id": "org-del"}, headers=auth_headers)
    client.post("/api/v1/motions/", json={
        "organization_id": "org-del",
        "text": "Mocion a eliminar",
        "id": "motion-delete-test"
    }, headers=auth_headers)

    response = client.delete("/api/v1/motions/motion-delete-test", headers=auth_headers)
    assert response.status_code == 204

    get_res = client.get("/api/v1/motions/motion-delete-test")
    assert get_res.status_code == 404
