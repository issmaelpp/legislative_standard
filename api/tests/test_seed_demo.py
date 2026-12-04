from collections import Counter
from datetime import datetime, timezone

import pytest
from sqlmodel import select

from app.database.seed_demo import seed_demo
from app.database.import_concejales import load_catalog
from app.models import (
    Person, Event, Motion, VoteEvent, Vote, Count, AttendanceRecord,
    LegislativeStage, CitizenNote, CitizenNoteStatusHistory, DocumentTemplate,
)
from app.services.templates import build_note_context, build_motion_context, render_template


@pytest.fixture
def demo(session):
    seed_demo(session)
    session.commit()
    return session


def test_rerun_preserves_existing_data_and_adds_nothing(demo):
    person = demo.exec(select(Person)).first()
    person.summary = "Edición local que debe conservarse"
    demo.commit()
    original = {table: demo.connection().exec_driver_sql(f'SELECT * FROM "{table}"').fetchall()
                for table in Person.metadata.tables}
    assert seed_demo(demo) == {}
    demo.commit()
    for table, rows in original.items():
        assert demo.connection().exec_driver_sql(f'SELECT * FROM "{table}"').fetchall() == rows


def test_public_information_and_simulated_records_are_distinguished(demo):
    people = demo.exec(select(Person)).all()
    assert len(people) == 13
    assert {person.name for person in people} == {
        item["name"].strip() for item in load_catalog()["people"]
    }
    assert all(person.email is None and person.national_identity is None for person in people)
    assert all(person.sources[0]["url"] == load_catalog()["sources"]["institutional"]["url"] for person in people)
    sessions = demo.exec(select(Event)).all()
    assert len([event for event in sessions if event.status == "finished"]) == 22
    assert all("[DEMO]" in event.description for event in sessions)
    assert all("[DEMO]" in vote.identifier and "simulado" in vote.sources[0]["note"]
               for vote in demo.exec(select(VoteEvent)).all())
    assert all(motion.creator_id is None and motion.identifier.startswith("DEMO-")
               for motion in demo.exec(select(Motion)).all())


def test_votes_counts_attendance_and_readings_are_consistent(demo):
    assert demo.connection().exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
    for event in demo.exec(select(VoteEvent)).all():
        votes = demo.exec(select(Vote).where(Vote.vote_event_id == event.id)).all()
        totals = Counter(vote.option.value for vote in votes)
        counts = demo.exec(select(Count).where(Count.vote_event_id == event.id)).all()
        assert len(votes) == 13
        assert {count.option: count.value for count in counts} == event.counts
        assert all(count.value == totals[count.option] for count in counts)
        attendance = demo.exec(select(AttendanceRecord).where(
            AttendanceRecord.event_id == event.legislative_session_id)).all()
        assert {record.person_id for record in attendance if record.status == "present"} == {
            vote.voter_id for vote in votes if vote.option == "yes"}
        for stage in demo.exec(select(LegislativeStage).where(LegislativeStage.vote_event_id == event.id)).all():
            assert stage.date == event.start_date
            assert stage.motion_id == event.motion_id
    leasing = demo.exec(select(LegislativeStage).where(
        LegislativeStage.motion_id == "demo-motion-leasing")).all()
    assert [(stage.stage.value, stage.date) for stage in leasing] == [
        ("first_reading", "2026-07-29"), ("second_reading", "2026-08-12")]
    assert demo.get(Motion, "demo-motion-medicamentos").workflow_status == "vetoed"
    assert demo.get(Motion, "demo-motion-reforma-carta").result is None


def test_note_timelines_and_template_rendering(demo):
    for note in demo.exec(select(CitizenNote)).all():
        history = demo.exec(select(CitizenNoteStatusHistory).where(
            CitizenNoteStatusHistory.note_id == note.id).order_by(CitizenNoteStatusHistory.changed_at)).all()
        assert history[0].status == "received"
        assert history[-1].status == note.status
        assert history[0].changed_at == datetime.fromisoformat(note.received_at)
        assert all(
            entry.changed_at <= datetime(2026, 10, 9, tzinfo=timezone.utc)
            for entry in history
        )
        assert note.citizen_phone is None and note.citizen_document is None
        if note.resolution_date:
            assert note.resolution_date >= note.received_at[:10]
        if note.derived_date:
            assert note.derived_date >= note.resolution_date
    note = demo.get(CitizenNote, "demo-note-09")
    motion = demo.get(Motion, "demo-motion-esi")
    for template in demo.exec(select(DocumentTemplate)).all():
        context = build_motion_context(demo, motion) if template.template_type in {
            "ordinance", "declaration"} else build_note_context(demo, note)
        rendered, unresolved = render_template(template.content, context)
        assert unresolved == []
        assert "SIN VALIDEZ OFICIAL" in rendered
