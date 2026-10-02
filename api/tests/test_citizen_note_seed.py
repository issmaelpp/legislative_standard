import pytest
from sqlmodel import Session, select
from fastapi.testclient import TestClient
from typing import Dict


def _run_seed(session: Session):
    from app.database.seed import _seed_data
    _seed_data(session)


def test_seed_creates_eight_notes(session: Session):
    _run_seed(session)
    from app.models.citizen_note import CitizenNote
    count = session.exec(select(CitizenNote)).all()
    assert len(count) >= 8, f"Expected >= 8 notes, got {len(count)}"


def test_seed_notes_have_unique_tracking_numbers(session: Session):
    _run_seed(session)
    from app.models.citizen_note import CitizenNote
    notes = session.exec(select(CitizenNote)).all()
    tracking_numbers = [n.tracking_number for n in notes]
    assert len(tracking_numbers) == len(set(tracking_numbers))


def test_seed_notes_have_various_statuses(session: Session):
    _run_seed(session)
    from app.models.citizen_note import CitizenNote
    notes = session.exec(select(CitizenNote)).all()
    statuses = {n.status for n in notes}
    assert len(statuses) >= 5, f"Expected >= 5 different statuses, got {len(statuses)}: {statuses}"


def test_seed_is_idempotent(session: Session):
    _run_seed(session)
    from app.models.citizen_note import CitizenNote
    count_before = len(session.exec(select(CitizenNote)).all())
    _run_seed(session)
    count_after = len(session.exec(select(CitizenNote)).all())
    assert count_before == count_after


def test_seed_templates_exist(session: Session):
    _run_seed(session)
    from app.models.document_template import DocumentTemplate
    templates = session.exec(select(DocumentTemplate)).all()
    assert len(templates) >= 5, f"Expected >= 5 templates, got {len(templates)}"
