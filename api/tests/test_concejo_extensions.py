"""Tests for Concejo extension models and endpoints (LegislativeStage, CommitteeReport, AgendaItem, AttendanceRecord, Minutes)."""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models import Organization, Person, Motion, Event


ORG_ID = "org-ext-test"
PERSON_ID = "person-ext-test"
MOTION_ID = "motion-ext-test"
EVENT_ID = "event-ext-test"


@pytest.fixture(autouse=True)
def setup_data(session: Session):
    org = session.get(Organization, ORG_ID)
    if not org:
        org = Organization(id=ORG_ID, name="Test Org Ext", classification="legislature")
        session.add(org)
    person = session.get(Person, PERSON_ID)
    if not person:
        person = Person(id=PERSON_ID, name="Test Person Ext")
        session.add(person)
    motion = session.get(Motion, MOTION_ID)
    if not motion:
        motion = Motion(id=MOTION_ID, organization_id=ORG_ID, text="Test motion text", classification="ordinance")
        session.add(motion)
    event = session.get(Event, EVENT_ID)
    if not event:
        event = Event(id=EVENT_ID, name="Test Event Ext", classification="ordinary_session", status="scheduled")
        session.add(event)
    session.commit()


class TestLegislativeStageCRUD:
    def test_create_legislative_stage(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/legislative-stages/", json={
            "motion_id": MOTION_ID,
            "stage": "first_reading",
            "date": "2024-01-15",
            "result": "pass"
        }, headers=auth_headers)
        assert r.status_code == 201
        data = r.json()
        assert data["stage"] == "first_reading"
        assert data["motion_id"] == MOTION_ID

    def test_read_legislative_stages(self, client: TestClient):
        r = client.get("/api/v1/legislative-stages/")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_filter_by_motion(self, client: TestClient, auth_headers: dict):
        client.post("/api/v1/legislative-stages/", json={
            "motion_id": MOTION_ID, "stage": "general", "date": "2024-02-01"
        }, headers=auth_headers)
        r = client.get(f"/api/v1/legislative-stages/?motion_id={MOTION_ID}")
        assert r.status_code == 200
        items = r.json()
        assert all(i["motion_id"] == MOTION_ID for i in items)

    def test_update_legislative_stage(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/legislative-stages/", json={
            "motion_id": MOTION_ID, "stage": "general", "date": "2024-01-01"
        }, headers=auth_headers)
        ls_id = r.json()["id"]

        r2 = client.put(f"/api/v1/legislative-stages/{ls_id}", json={
            "motion_id": MOTION_ID, "stage": "particular", "date": "2024-01-02"
        }, headers=auth_headers)
        assert r2.status_code == 200
        assert r2.json()["stage"] == "particular"

    def test_delete_legislative_stage(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/legislative-stages/", json={
            "motion_id": MOTION_ID, "stage": "general"
        }, headers=auth_headers)
        ls_id = r.json()["id"]
        r2 = client.delete(f"/api/v1/legislative-stages/{ls_id}", headers=auth_headers)
        assert r2.status_code == 204


class TestCommitteeReportCRUD:
    def test_create_committee_report(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/committee-reports/", json={
            "organization_id": ORG_ID,
            "motion_id": MOTION_ID,
            "classification": "majority",
            "recommendation": "favorable",
            "text": "Test report text"
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["classification"] == "majority"

    def test_read_committee_reports(self, client: TestClient):
        r = client.get("/api/v1/committee-reports/")
        assert r.status_code == 200

    def test_filter_by_classification(self, client: TestClient, auth_headers: dict):
        client.post("/api/v1/committee-reports/", json={
            "organization_id": ORG_ID, "motion_id": MOTION_ID,
            "classification": "unanimous", "recommendation": "favorable"
        }, headers=auth_headers)
        r = client.get("/api/v1/committee-reports/?classification=unanimous")
        assert r.status_code == 200

    def test_delete_committee_report(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/committee-reports/", json={
            "organization_id": ORG_ID, "motion_id": MOTION_ID,
            "classification": "majority", "recommendation": "favorable"
        }, headers=auth_headers)
        cr_id = r.json()["id"]
        r2 = client.delete(f"/api/v1/committee-reports/{cr_id}", headers=auth_headers)
        assert r2.status_code == 204


class TestAgendaItemCRUD:
    def test_create_agenda_item(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/agenda-items/", json={
            "event_id": EVENT_ID,
            "order": 1,
            "classification": "project",
            "motion_id": MOTION_ID,
            "has_committee_report": True
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["order"] == 1

    def test_agenda_items_ordered_by_order(self, client: TestClient, auth_headers: dict):
        client.post("/api/v1/agenda-items/", json={
            "event_id": EVENT_ID, "order": 3, "classification": "communication", "has_committee_report": False
        }, headers=auth_headers)
        client.post("/api/v1/agenda-items/", json={
            "event_id": EVENT_ID, "order": 1, "classification": "project", "has_committee_report": False
        }, headers=auth_headers)
        r = client.get(f"/api/v1/agenda-items/?event_id={EVENT_ID}")
        assert r.status_code == 200
        items = r.json()
        orders = [i["order"] for i in items if i["event_id"] == EVENT_ID]
        assert orders == sorted(orders)

    def test_delete_agenda_item(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/agenda-items/", json={
            "event_id": EVENT_ID, "order": 99, "classification": "debate_item", "has_committee_report": False
        }, headers=auth_headers)
        ai_id = r.json()["id"]
        r2 = client.delete(f"/api/v1/agenda-items/{ai_id}", headers=auth_headers)
        assert r2.status_code == 204


class TestAttendanceRecordCRUD:
    def test_create_attendance(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/attendance/", json={
            "event_id": EVENT_ID,
            "person_id": PERSON_ID,
            "status": "present"
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["status"] == "present"

    def test_filter_by_event(self, client: TestClient, auth_headers: dict):
        r = client.get(f"/api/v1/attendance/?event_id={EVENT_ID}")
        assert r.status_code == 200

    def test_delete_attendance(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/attendance/", json={
            "event_id": EVENT_ID, "person_id": PERSON_ID, "status": "absent_without_notice"
        }, headers=auth_headers)
        ar_id = r.json()["id"]
        r2 = client.delete(f"/api/v1/attendance/{ar_id}", headers=auth_headers)
        assert r2.status_code == 204


class TestMinutesCRUD:
    def test_create_minutes(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/minutes/", json={
            "event_id": EVENT_ID,
            "text": "Test minutes content",
            "approval_status": "pending"
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["approval_status"] == "pending"

    def test_patch_minutes_approval(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/minutes/", json={
            "event_id": EVENT_ID, "text": "Test content", "approval_status": "pending"
        }, headers=auth_headers)
        min_id = r.json()["id"]

        r2 = client.patch(f"/api/v1/minutes/{min_id}", json={
            "approval_status": "approved"
        }, headers=auth_headers)
        assert r2.status_code == 200
        assert r2.json()["approval_status"] == "approved"

    def test_delete_minutes(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/minutes/", json={
            "event_id": EVENT_ID, "text": "Delete me", "approval_status": "pending"
        }, headers=auth_headers)
        min_id = r.json()["id"]
        r2 = client.delete(f"/api/v1/minutes/{min_id}", headers=auth_headers)
        assert r2.status_code == 204


class TestMotionWorkflowStatus:
    def test_create_motion_with_workflow(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/motions/", json={
            "organization_id": ORG_ID,
            "text": "Workflow test",
            "workflow_status": "introduced"
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["workflow_status"] == "introduced"


class TestQuorumFields:
    def test_org_quorum_threshold(self, client: TestClient, auth_headers: dict, session: Session):
        r = client.post("/api/v1/organizations/", json={
            "name": "Quorum Org",
            "classification": "legislature",
            "quorum_threshold": 7
        }, headers=auth_headers)
        assert r.status_code == 201
        assert r.json()["quorum_threshold"] == 7

    def test_event_quorum_fields(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/events/", json={
            "name": "Quorum Event",
            "classification": "ordinary_session",
            "status": "finished",
            "quorum_achieved": True,
            "members_present_at_opening": 10
        }, headers=auth_headers)
        assert r.status_code == 201
        data = r.json()
        assert data["quorum_achieved"] is True
        assert data["members_present_at_opening"] == 10


class TestRBACProtection:
    def test_create_legislative_stage_no_auth(self, client: TestClient):
        r = client.post("/api/v1/legislative-stages/", json={
            "motion_id": MOTION_ID, "stage": "general"
        })
        assert r.status_code == 401

    def test_create_committee_report_no_auth(self, client: TestClient):
        r = client.post("/api/v1/committee-reports/", json={
            "organization_id": ORG_ID, "motion_id": MOTION_ID,
            "classification": "majority", "recommendation": "favorable"
        })
        assert r.status_code == 401

    def test_create_agenda_item_no_auth(self, client: TestClient):
        r = client.post("/api/v1/agenda-items/", json={
            "event_id": EVENT_ID, "order": 1, "classification": "project",
            "has_committee_report": False
        })
        assert r.status_code == 401

    def test_create_attendance_no_auth(self, client: TestClient):
        r = client.post("/api/v1/attendance/", json={
            "event_id": EVENT_ID, "person_id": PERSON_ID, "status": "present"
        })
        assert r.status_code == 401

    def test_patch_minutes_no_auth(self, client: TestClient, auth_headers: dict):
        r = client.post("/api/v1/minutes/", json={
            "event_id": EVENT_ID, "text": "Test", "approval_status": "pending"
        }, headers=auth_headers)
        min_id = r.json()["id"]
        client.cookies.clear()
        r2 = client.patch(f"/api/v1/minutes/{min_id}", json={
            "approval_status": "approved"
        })
        assert r2.status_code == 401
