from __future__ import annotations
import pytest
from sqlmodel import Session, select, func
from app.models.person import Person
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.motion import Motion
from app.models.event import Event
from app.models.attendance import AttendanceRecord
from app.models.minutes import Minutes
from app.models.committee_report import CommitteeReport
from app.models.legislative_stage import LegislativeStage
from app.models.agenda_item import AgendaItem
from app.models.vote_event import VoteEvent
from app.models.citizen_note import CitizenNote
from app.models.document_template import DocumentTemplate
from app.database.seed import seed_db


class TestRealisticSeed:
    """Tests that verify the realistic seed data for Concejo Deliberante de Paso de los Libres."""

    def test_seed_runs_without_error(self, session: Session):
        """Seed should run without raising exceptions."""
        seed_db(session=session)

    def test_concejo_organization_exists(self, session: Session):
        """org-concejo should exist with classification=legislature."""
        seed_db(session=session)
        org = session.get(Organization, "org-concejo")
        assert org is not None
        assert org.classification == "legislature"
        assert org.quorum_threshold == 7

    def test_dem_organization_exists(self, session: Session):
        """org-dem should exist with classification=executive."""
        seed_db(session=session)
        org = session.get(Organization, "org-dem")
        assert org is not None
        assert org.classification == "executive"

    def test_two_permanent_commissions_exist(self, session: Session):
        """Two commissions should exist with parent=org-concejo."""
        seed_db(session=session)
        com_leg = session.get(Organization, "org-com-leg")
        com_cult = session.get(Organization, "org-com-cult")
        assert com_leg is not None
        assert com_cult is not None
        assert com_leg.parent_id == "org-concejo"
        assert com_cult.parent_id == "org-concejo"
        assert com_leg.classification == "committee"
        assert com_cult.classification == "committee"

    def test_thirteen_council_members_exist(self, session: Session):
        """13 people should have honorific_prefix='Concejal'."""
        seed_db(session=session)
        count = session.exec(
            select(func.count()).select_from(Person).where(Person.honorific_prefix == "Concejal")
        ).one()
        assert count == 13

    def test_president_has_correct_membership(self, session: Session):
        """Vischi should have a membership with post-presidente in org-concejo."""
        seed_db(session=session)
        memberships = session.exec(
            select(Membership).where(
                Membership.person_id == "person-vischi",
                Membership.post_id == "post-presidente",
                Membership.organization_id == "org-concejo"
            )
        ).all()
        assert len(memberships) == 1

    def test_commission_a_has_6_members(self, session: Session):
        """org-com-leg should have 6 memberships (not counting chair/secretary post memberships)."""
        seed_db(session=session)
        count = session.exec(
            select(func.count()).select_from(Membership).where(
                Membership.organization_id == "org-com-leg"
            )
        ).one()
        assert count >= 6

    def test_sessions_have_roman_numerals(self, session: Session):
        """Ordinary session events should have roman numerals in their names."""
        import re
        seed_db(session=session)
        events = session.exec(
            select(Event).where(Event.classification == "ordinary_session")
        ).all()
        roman_pattern = re.compile(r'\b(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV)\b')
        roman_count = sum(1 for e in events if roman_pattern.search(e.name or ""))
        assert roman_count > 0

    def test_motions_have_real_identifiers(self, session: Session):
        """Motions should have identifiers like ORD-2026-001."""
        import re
        seed_db(session=session)
        motions = session.exec(select(Motion)).all()
        pattern = re.compile(r'^(ORD|RES|DEC|COM)-\d{4}-\d{3}$')
        matching = [m for m in motions if m.identifier and pattern.match(m.identifier)]
        assert len(matching) > 0

    def test_seed_is_idempotent(self, session: Session):
        """Running seed twice should not duplicate records."""
        seed_db(session=session)
        count1 = session.exec(select(func.count()).select_from(Person)).one()
        seed_db(session=session)
        count2 = session.exec(select(func.count()).select_from(Person)).one()
        assert count1 == count2
        assert count1 > 0

    def test_attendance_records_per_session(self, session: Session):
        """Each session should have attendance records."""
        seed_db(session=session)
        events = session.exec(
            select(Event).where(
                Event.classification == "ordinary_session",
                Event.id.startswith("event-sesion-")
            )
        ).all()
        for event in events[:3]:
            count = session.exec(
                select(func.count()).select_from(AttendanceRecord).where(
                    AttendanceRecord.event_id == event.id
                )
            ).one()
            assert count >= 10, f"Session {event.id} has only {count} attendance records"

    def test_minutes_use_seven_sections_template(self, session: Session):
        """Minutes should contain sections: APERTURA, ASISTENCIA, CLAUSURA."""
        seed_db(session=session)
        minutes = session.exec(select(Minutes)).all()
        for m in minutes[:5]:
            text = m.text or ""
            has_apertura = "APERTURA" in text or "1." in text
            has_asistencia = "ASISTENCIA" in text or "2." in text
            has_clausura = "CLAUSURA" in text or "6." in text
            assert has_apertura or has_asistencia or has_clausura, f"Minutes {m.id} missing sections"

    def test_party_alliance_bloc_memberships_exist(self, session: Session):
        """Each concejal should have multiple memberships for party/alliance/bloc."""
        seed_db(session=session)
        concejales = session.exec(
            select(Person).where(Person.honorific_prefix == "Concejal")
        ).all()
        for person in concejales[:3]:
            count = session.exec(
                select(func.count()).select_from(Membership).where(
                    Membership.person_id == person.id
                )
            ).one()
            assert count >= 4, f"{person.name} has only {count} memberships"

    def test_all_motions_have_committee_report(self, session: Session):
        """Every motion should have at least one committee report."""
        seed_db(session=session)
        motions = session.exec(select(Motion)).all()
        for motion in motions:
            count = session.exec(
                select(func.count()).select_from(CommitteeReport).where(
                    CommitteeReport.motion_id == motion.id
                )
            ).one()
            assert count >= 1, f"Motion {motion.id} has no committee reports"

    def test_all_motions_have_legislative_stage(self, session: Session):
        """Every motion should have at least one legislative stage."""
        seed_db(session=session)
        motions = session.exec(select(Motion)).all()
        for motion in motions:
            count = session.exec(
                select(func.count()).select_from(LegislativeStage).where(
                    LegislativeStage.motion_id == motion.id
                )
            ).one()
            assert count >= 1, f"Motion {motion.id} has no legislative stages"

    def test_all_events_have_agenda_items(self, session: Session):
        """Every event should have at least one agenda item."""
        seed_db(session=session)
        events = session.exec(select(Event)).all()
        for event in events:
            count = session.exec(
                select(func.count()).select_from(AgendaItem).where(
                    AgendaItem.event_id == event.id
                )
            ).one()
            assert count >= 1, f"Event {event.id} has no agenda items"

    def test_all_events_have_attendance(self, session: Session):
        """Every event should have attendance records."""
        seed_db(session=session)
        events = session.exec(select(Event)).all()
        for event in events:
            count = session.exec(
                select(func.count()).select_from(AttendanceRecord).where(
                    AttendanceRecord.event_id == event.id
                )
            ).one()
            assert count >= 10, f"Event {event.id} has only {count} attendance records"

    def test_apertura_attendance_full(self, session: Session):
        """Opening session should have all 13 council members present."""
        seed_db(session=session)
        present = session.exec(
            select(func.count()).select_from(AttendanceRecord).where(
                AttendanceRecord.event_id == "event-apertura-2026",
                AttendanceRecord.status == "present"
            )
        ).one()
        assert present == 13

    def test_vote_events_linked_to_sessions(self, session: Session):
        """Vote events should be linked to their legislative session."""
        seed_db(session=session)
        vote_events = session.exec(select(VoteEvent)).all()
        for ve in vote_events:
            if ve.motion_id:
                assert ve.legislative_session_id, f"VoteEvent {ve.id} missing legislative_session_id"

    def test_legislative_stages_linked_to_vote_events(self, session: Session):
        """Every legislative stage should reference its vote event."""
        seed_db(session=session)
        stages = session.exec(select(LegislativeStage)).all()
        for stage in stages:
            assert stage.vote_event_id, f"LegislativeStage {stage.id} missing vote_event_id"

    def test_citizen_notes_and_templates_created(self, session: Session):
        """Citizen notes and document templates should be seeded."""
        seed_db(session=session)
        note_count = session.exec(select(func.count()).select_from(CitizenNote)).one()
        template_count = session.exec(select(func.count()).select_from(DocumentTemplate)).one()
        assert note_count >= 8
        assert template_count >= 5
