"""Tests for enum validation on API endpoints."""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models import Organization, Person, Motion, Event, VoteEvent


ORG_ID = "org-test-enum"


def _ensure_org(session: Session):
    org = session.get(Organization, ORG_ID)
    if not org:
        org = Organization(id=ORG_ID, name="Test Org", classification="legislature")
        session.add(org)
        session.commit()


def _ensure_person(session: Session):
    person = session.get(Person, "person-test-enum")
    if not person:
        person = Person(id="person-test-enum", name="Test Person", gender="male")
        session.add(person)
        session.commit()


@pytest.fixture(autouse=True)
def setup_data(session: Session):
    _ensure_org(session)
    _ensure_person(session)


class TestMotionEnums:
    def test_valid_classification_ordinance(self, client: TestClient, auth_headers: dict, session: Session):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test ordinance",
            "classification": "ordinance"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_classification_resolution(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test resolution",
            "classification": "resolution"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_classification_declaration(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test declaration",
            "classification": "declaration"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_classification_communication(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test communication",
            "classification": "communication"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_classification_procedural(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test procedural",
            "classification": "procedural"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_classification_rejected(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Bad classification",
            "classification": "ordenanza"
        }, headers=auth_headers)
        assert r.status_code == 422

    def test_valid_requirement_simple_majority(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test motion",
            "requirement": "simple_majority"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_result_pass(self, client: TestClient, auth_headers: dict, session: Session):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test motion",
            "result": "pass"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_result_rejected(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Test motion",
            "result": "aprobado"
        }, headers=auth_headers)
        assert r.status_code == 422


class TestEventEnums:
    def test_valid_classification_ordinary(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/events/", json={
            "name": "Test Event",
            "classification": "ordinary_session"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_status_scheduled(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/events/", json={
            "name": "Test Event",
            "status": "scheduled"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_status_rejected(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/events/", json={
            "name": "Test Event",
            "status": "programada"
        }, headers=auth_headers)
        assert r.status_code == 422


class TestVoteEnums:
    def test_valid_option_yes(self, client: TestClient, auth_headers: dict, session: Session):
        ve = VoteEvent(id="ve-test-enum", organization_id=ORG_ID, classification="nominal", result="pass")
        session.add(ve)
        session.commit()
        r = client.post("/api/v1/vote-events/{}/votes".format("ve-test-enum"), json={
            "option": "yes",
            "voter_id": "person-test-enum"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_option_abstain_rejected(self, client: TestClient, auth_headers: dict, session: Session):
        r = client.post("/api/v1/vote-events/ve-test-enum/votes", json={
            "option": "abstain",
            "voter_id": "person-test-enum"
        }, headers=auth_headers)
        assert r.status_code == 422


class TestOrganizationEnums:
    def test_valid_classification_committee(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/organizations/", json={
            "name": "Test Committee",
            "classification": "committee"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_valid_classification_party(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/organizations/", json={
            "name": "Test Party",
            "classification": "party"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_classification_rejected(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/organizations/", json={
            "name": "Bad Org",
            "classification": "comision"
        }, headers=auth_headers)
        assert r.status_code == 422


class TestPersonGenderEnum:
    def test_valid_gender_male(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/people/", json={
            "name": "Test Person",
            "gender": "male"
        }, headers=auth_headers)
        assert r.status_code == 201

    def test_invalid_gender_rejected(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/people/", json={
            "name": "Test Person",
            "gender": "masculino"
        }, headers=auth_headers)
        assert r.status_code == 422
