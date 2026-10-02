import pytest
from fastapi.testclient import TestClient
from typing import Dict
from sqlmodel import Session

from app.services.attendance_analysis import update_quorum, notable_absences


class TestQuorum:
    def test_quorum_achieved(self, session: Session):
        from app.models.organization import Organization
        from app.models.event import Event
        from app.models.person import Person
        from app.models.attendance import AttendanceRecord
        from app.models.enums import EventStatus, AttendanceStatus

        org = Organization(id="q-org", name="Q Org", classification="legislature", quorum_threshold=3)
        session.add(org)
        session.commit()

        event = Event(
            id="q-event", name="Sesion Q", organization_id="q-org",
            classification="ordinary_session", status=EventStatus.SCHEDULED,
            start_date="2026-01-01",
        )
        session.add(event)
        session.commit()

        for i in range(5):
            p = Person(id=f"q-p{i}", name=f"Person Q{i}")
            session.add(p)
        session.commit()

        for i in range(3):
            ar = AttendanceRecord(
                id=f"q-ar{i}", event_id="q-event", person_id=f"q-p{i}",
                status=AttendanceStatus.PRESENT,
            )
            session.add(ar)
        session.commit()

        update_quorum(session, "q-event")
        session.refresh(event)
        assert event.quorum_achieved is True
        assert event.members_present_at_opening == 3

    def test_quorum_not_achieved(self, session: Session):
        from app.models.organization import Organization
        from app.models.event import Event
        from app.models.person import Person
        from app.models.attendance import AttendanceRecord
        from app.models.enums import EventStatus, AttendanceStatus

        org = Organization(id="q-org2", name="Q Org 2", classification="legislature", quorum_threshold=5)
        session.add(org)
        session.commit()

        event = Event(
            id="q-event2", name="Sesion Q2", organization_id="q-org2",
            classification="ordinary_session", status=EventStatus.SCHEDULED,
            start_date="2026-01-01",
        )
        session.add(event)
        session.commit()

        for i in range(3):
            p = Person(id=f"q2-p{i}", name=f"Person Q2-{i}")
            session.add(p)
        session.commit()

        for i in range(3):
            ar = AttendanceRecord(
                id=f"q2-ar{i}", event_id="q-event2", person_id=f"q2-p{i}",
                status=AttendanceStatus.PRESENT,
            )
            session.add(ar)
        session.commit()

        update_quorum(session, "q-event2")
        session.refresh(event)
        assert event.quorum_achieved is False

    def test_quorum_no_threshold(self, session: Session):
        from app.models.organization import Organization
        from app.models.event import Event
        from app.models.person import Person
        from app.models.attendance import AttendanceRecord
        from app.models.enums import EventStatus, AttendanceStatus

        org = Organization(id="q-org3", name="Q Org 3", classification="legislature")
        session.add(org)
        session.commit()

        event = Event(
            id="q-event3", name="Sesion Q3", organization_id="q-org3",
            classification="ordinary_session", status=EventStatus.SCHEDULED,
            start_date="2026-01-01",
        )
        session.add(event)
        session.commit()

        update_quorum(session, "q-event3")
        session.refresh(event)
        assert event.quorum_achieved is None

    def test_quorum_after_attendance_api(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "qa-org", "name": "QA Org", "classification": "legislature", "quorum_threshold": 1
        }, headers=auth_headers)
        client.post("/api/v1/events/", json={
            "id": "qa-event", "name": "QA Event",
            "organization_id": "qa-org", "classification": "ordinary_session",
            "status": "scheduled", "start_date": "2026-01-01",
        }, headers=auth_headers)
        client.post("/api/v1/people/", json={
            "id": "qa-p", "name": "QA Person"
        }, headers=auth_headers)

        r = client.post("/api/v1/attendance/", json={
            "event_id": "qa-event", "person_id": "qa-p", "status": "present",
        }, headers=auth_headers)
        assert r.status_code == 201

        r_ev = client.get("/api/v1/events/qa-event")
        assert r_ev.status_code == 200
        assert r_ev.json()["quorum_achieved"] is True


class TestNotableAbsences:
    def test_notable_absences_empty(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "na-org", "name": "NA Org"
        }, headers=auth_headers)
        r = client.get("/api/v1/attendance/notable-absences?organization_id=na-org", headers=auth_headers)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_notable_absences_requires_staff(self, client: TestClient):
        r = client.get("/api/v1/attendance/notable-absences?organization_id=na-org")
        assert r.status_code == 401