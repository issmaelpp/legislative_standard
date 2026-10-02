from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict


def test_create_vote_event_success(client: TestClient, auth_headers: Dict[str, str]):
    payload = {
        "identifier": "VOT-2024-001",
        "classification": "nominal",
        "start_date": "2024-06-15T14:00:00",
        "result": "pass"
    }
    response = client.post("/api/v1/vote-events/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["identifier"] == "VOT-2024-001"
    assert data["result"] == "pass"


def test_create_vote_event_with_motion(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Camara", "id": "org-ve-test"}, headers=auth_headers)
    client.post("/api/v1/motions/", json={
        "organization_id": "org-ve-test",
        "text": "Mocion de prueba",
        "id": "motion-ve-test"
    }, headers=auth_headers)

    payload = {
        "identifier": "VOT-2024-002",
        "motion_id": "motion-ve-test",
        "organization_id": "org-ve-test",
        "result": "fail"
    }
    response = client.post("/api/v1/vote-events/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["motion_id"] == "motion-ve-test"


def test_list_vote_events_with_filters(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org VE", "id": "org-ve-filter"}, headers=auth_headers)
    client.post("/api/v1/motions/", json={
        "organization_id": "org-ve-filter",
        "text": "M1",
        "id": "motion-filter-1"
    }, headers=auth_headers)
    client.post("/api/v1/motions/", json={
        "organization_id": "org-ve-filter",
        "text": "M2",
        "id": "motion-filter-2"
    }, headers=auth_headers)

    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-1",
        "motion_id": "motion-filter-1",
        "organization_id": "org-ve-filter",
        "result": "pass"
    }, headers=auth_headers)
    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-2",
        "motion_id": "motion-filter-2",
        "organization_id": "org-ve-filter",
        "result": "fail"
    }, headers=auth_headers)

    response = client.get("/api/v1/vote-events/?result=pass")
    data = response.json()
    assert len(data) == 1
    assert data[0]["identifier"] == "VE-1"

    response = client.get("/api/v1/vote-events/?motion_id=motion-filter-2")
    data = response.json()
    assert len(data) == 1
    assert data[0]["result"] == "fail"


def test_create_individual_vote(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org", "id": "org-vote"}, headers=auth_headers)
    client.post("/api/v1/people/", json={"name": "Legislador A", "id": "person-voter"}, headers=auth_headers)
    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-VOTE-TEST",
        "id": "vote-event-test"
    }, headers=auth_headers)

    payload = {
        "option": "yes",
        "voter_id": "person-voter",
        "group": "bloque-oficialista"
    }
    response = client.post("/api/v1/vote-events/vote-event-test/votes/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["option"] == "yes"
    assert data["voter_id"] == "person-voter"


def test_list_votes_for_vote_event(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/people/", json={"name": "V1", "id": "voter-1"}, headers=auth_headers)
    client.post("/api/v1/people/", json={"name": "V2", "id": "voter-2"}, headers=auth_headers)
    client.post("/api/v1/vote-events/", json={"id": "ve-list-test"}, headers=auth_headers)

    client.post("/api/v1/vote-events/ve-list-test/votes/", json={
        "option": "yes",
        "voter_id": "voter-1"
    }, headers=auth_headers)
    client.post("/api/v1/vote-events/ve-list-test/votes/", json={
        "option": "no",
        "voter_id": "voter-2"
    }, headers=auth_headers)

    response = client.get("/api/v1/vote-events/ve-list-test/votes/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_delete_vote_event(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-DEL",
        "id": "ve-delete-test"
    }, headers=auth_headers)

    response = client.delete("/api/v1/vote-events/ve-delete-test", headers=auth_headers)
    assert response.status_code == 204

    get_res = client.get("/api/v1/vote-events/ve-delete-test")
    assert get_res.status_code == 404


def test_list_vote_events_with_legislative_session_filter(client: TestClient, auth_headers: Dict[str, str]):
    client.post("/api/v1/organizations/", json={"name": "Org VE Session", "id": "org-ve-session"}, headers=auth_headers)
    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-SESSION-1",
        "organization_id": "org-ve-session",
        "legislative_session_id": "event-session-1"
    }, headers=auth_headers)
    client.post("/api/v1/vote-events/", json={
        "identifier": "VE-SESSION-2",
        "organization_id": "org-ve-session",
        "legislative_session_id": "event-session-2"
    }, headers=auth_headers)

    response = client.get("/api/v1/vote-events/?legislative_session_id=event-session-1")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["identifier"] == "VE-SESSION-1"
