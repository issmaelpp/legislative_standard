from sqlmodel import select

from app.database.seed_demo import seed_demo
from app.database.import_session_news import import_session_news
from app.models import Event, AttendanceRecord, Minutes


def test_news_import_preserves_demo_relations_and_uses_documented_dates(session):
    seed_demo(session)
    event = session.get(Event, "demo-session-2026-09-23")
    event.recording_url = "https://example.org/recording"
    session.commit()
    assert import_session_news(session) == {"created": 24, "updated": 22}
    session.commit()
    events = session.exec(select(Event)).all()
    published = [e for e in events if any(s.get("kind") == "official_session_news" for s in e.sources)]
    assert len(published) == 46
    assert {e.start_date[:4] for e in published} == {"2024", "2025", "2026"}
    assert all("Temas tratados:" in e.description for e in published)
    assert all(e.quorum_achieved is None for e in published)
    assert event.recording_url == "https://example.org/recording"
    assert event.sources[0]["related_data"] == "demo"
    assert len(session.exec(select(AttendanceRecord).where(AttendanceRecord.event_id == event.id)).all()) == 13
    assert session.exec(select(Minutes).where(Minutes.event_id == event.id)).first() is not None
    prep = session.get(Event, "news-session-2024-12-12")
    assert prep.start_date == "2024-12-10"
    assert prep.classification == "preparatory_session"
    assert prep.members_present_at_opening == 13
    assert session.get(Event, "news-session-2024-04-23").start_date == "2024-04-22"
    assert session.get(Event, "news-session-2024-06-24").organization_id == "news-org-juventud"
    assert session.get(Event, "demo-session-upcoming").status == "scheduled"
    assert import_session_news(session) == {"created": 0, "updated": 0}
    session.commit()
    assert session.connection().exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
