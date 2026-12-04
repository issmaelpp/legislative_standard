from datetime import datetime, timedelta, timezone

from sqlmodel import select

from app.database.seed_demo import seed_demo
from app.database.import_session_news import import_session_news
from app.database.import_session_orders_2026 import import_session_orders
from app.database.remove_demo import remove_demo
from app.models import (
    Event, Person, Organization, SessionOrderItem, Motion, AttendanceRecord,
    Minutes, Speech, CitizenNote, DocumentTemplate, GeneratedDocument, User, Token,
)


def test_removes_examples_and_preserves_documented_data_and_manual_edits(session):
    seed_demo(session)
    import_session_news(session)
    import_session_orders(session)
    session.add(User(id='test-user', email='legislador1@concejo.org', full_name='Carlos Diputado Gomez'))
    session.add(User(id='real-user', email='real@example.org', full_name='Usuario propio', is_superuser=True))
    session.flush()
    session.add(Token(user_id='test-user', token='fake-refresh-token',
                      expires_at=datetime.now(timezone.utc) + timedelta(days=1)))
    session.add(Motion(id='real-motion', text='Proyecto ingresado por el usuario', classification='ordinance', organization_id='demo-org-concejo'))
    session.add(GeneratedDocument(id='derived-example', template_id='demo-template-ordinance', rendered_text='Documento generado desde una plantilla de ejemplo'))
    session.add(Minutes(id='real-minutes', event_id='orders-2026-ordinaria-29', text='Acta ingresada por el usuario'))
    session.add(CitizenNote(id='real-note', tracking_number='REAL-1', citizen_name='Vecino', text='Solicitud del usuario', organization_id='demo-org-concejo', agenda_item_id='demo-session-2026-04-15-agenda-0'))
    session.commit()
    result = remove_demo(session)
    session.commit()
    assert result['removed']['attendance_record'] == 286
    assert result['removed']['event'] == 1
    assert result['removed']['user'] == 1
    assert session.get(User, 'real-user') is not None
    assert session.get(User, 'test-user') is None
    assert session.exec(select(Token)).all() == []
    assert len(session.exec(select(Event)).all()) == 53
    assert len(session.exec(select(Person)).all()) == 13
    assert len(session.exec(select(SessionOrderItem)).all()) == 740
    assert session.get(Motion, 'real-motion') is not None
    assert session.get(Minutes, 'real-minutes').text == 'Acta ingresada por el usuario'
    assert session.get(CitizenNote, 'real-note').agenda_item_id is None
    assert session.get(GeneratedDocument, 'derived-example') is None
    assert session.exec(select(Speech)).all() == []
    assert session.exec(select(AttendanceRecord)).all() == []
    assert session.exec(select(DocumentTemplate)).all() == []
    council = session.get(Organization, 'demo-org-concejo')
    assert council.quorum_threshold is None
    assert '[DEMO]' not in council.description
    assert not any(s.get('related_data') == 'demo' for e in session.exec(select(Event)).all() for s in e.sources)
    assert session.connection().exec_driver_sql('PRAGMA foreign_key_check').fetchall() == []
    assert remove_demo(session) == {'removed': {}, 'cleaned': {}}
    session.commit()
    # Los comandos de carga habituales no vuelven a insertar ejemplos.
    assert seed_demo(session, include_examples=False) == {}
    import_session_news(session)
    assert remove_demo(session) == {'removed': {}, 'cleaned': {}}


def test_public_seed_has_no_simulated_content(session):
    seed_demo(session, include_examples=False)
    session.commit()
    assert len(session.exec(select(Person)).all()) == 13
    assert len(session.exec(select(Event)).all()) == 22
    for model in [Motion, AttendanceRecord, Minutes, Speech, CitizenNote, DocumentTemplate]:
        assert session.exec(select(model)).all() == []
    assert all(org.quorum_threshold is None for org in session.exec(select(Organization)).all())
    assert remove_demo(session) == {'removed': {}, 'cleaned': {}}
