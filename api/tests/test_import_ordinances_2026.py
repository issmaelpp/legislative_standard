from sqlmodel import select, func

from app.database.seed_demo import seed_demo
from app.database.import_ordinances_2026 import import_ordinances
from app.models import Motion, VoteEvent, Vote, Count, CommitteeReport, LegislativeStage, AgendaItem, Event, Person


def test_official_catalog_replaces_demo_without_dangling_relationships(session):
    seed_demo(session)
    session.add(Motion(id="user-motion", organization_id="demo-org-concejo", text="Registro del usuario", classification="ordinance"))
    session.commit()
    people_before = session.exec(select(func.count()).select_from(Person)).one()
    events_before = session.exec(select(func.count()).select_from(Event)).one()
    assert import_ordinances(session) == {"created": 22, "updated": 0, "demo_removed": 31}
    session.commit()
    motions = session.exec(select(Motion)).all()
    official = [motion for motion in motions if motion.id.startswith("official-ordinance-")]
    assert len(official) == 22
    assert {motion.identifier for motion in official} == {f"{number}/26 C.D." for number in range(1681, 1703)}
    assert all(motion.classification == "ordinance" and motion.creator_id is None for motion in official)
    assert all(motion.sources[0]["local_url"].endswith('.pdf') for motion in official)
    assert len(session.get(Motion, "official-ordinance-2026-1684").sources) == 2
    assert session.get(Motion, "official-ordinance-2026-1700").date == "2026-08-13"
    assert session.get(Motion, "official-ordinance-2026-1693").workflow_status == "vetoed"
    assert session.get(Motion, "user-motion").text == "Registro del usuario"
    for model in [VoteEvent, Vote, Count, CommitteeReport, LegislativeStage]:
        assert session.exec(select(func.count()).select_from(model)).one() == 0
    assert all(item.motion_id is None for item in session.exec(select(AgendaItem)).all())
    assert session.exec(select(func.count()).select_from(Person)).one() == people_before
    assert session.exec(select(func.count()).select_from(Event)).one() == events_before
    assert session.connection().exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
    assert import_ordinances(session) == {"created": 0, "updated": 0, "demo_removed": 0}
    session.commit()
    seed_demo(session)
    session.commit()
    assert not any((motion.identifier or "").startswith("DEMO-") for motion in session.exec(select(Motion)).all())
