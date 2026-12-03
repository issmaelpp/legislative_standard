import csv
import pytest
from sqlmodel import select
from app.database.import_session_orders_2026 import import_session_orders, load_data, order_kind, ROOT
from app.database.seed_demo import seed_demo
from app.database.import_session_news import import_session_news
from app.models import Event, SessionOrderItem, AttendanceRecord


def test_import_preserves_sources_relations_and_all_blocks(session, client):
    seed_demo(session)
    import_session_news(session)
    session.commit()
    old = session.get(Event, 'demo-session-2026-05-06')
    old.recording_url = 'https://example.org/recording'
    description = old.description
    attendance_count = len(session.exec(select(AttendanceRecord)).all())
    result = import_session_orders(session)
    session.commit()
    assert result['blocks_created'] == 740
    assert result['sessions_created'] == 7
    blocks = session.exec(select(SessionOrderItem)).all()
    assert len(blocks) == 740
    assert len({block.event_id for block in blocks}) == 27
    assert old.start_date == '2026-05-05'
    assert old.description == description
    assert old.recording_url == 'https://example.org/recording'
    source = next(s for s in old.sources if s['kind'] == 'session_orders_2026')
    assert source['date_discrepancy']['previous_date'] == '2026-05-06'
    assert any(s['kind'] == 'official_session_news' for s in old.sources)
    assert len(session.exec(select(AttendanceRecord)).all()) == attendance_count
    assert not any(block.event_id == 'demo-session-upcoming' for block in blocks)
    assert any(block.is_fragment for block in blocks)
    assert any(block.order_kind == 'unclassified' for block in blocks)
    response = client.get('/api/v1/events/demo-session-2026-04-15/order-items')
    assert response.status_code == 200
    assert len(response.json()) == 21
    assert {b['order_kind'] for b in response.json()} == {'session_order'}
    assert any(block.order_kind == 'agenda' for block in blocks)
    assert response.json()[0]['source']['block']['texto_ocr']
    assert all(value == 0 for value in import_session_orders(session).values())
    import_session_news(session)
    assert old.start_date == '2026-05-05'
    assert any(s['kind'] == 'session_orders_2026' for s in old.sources)
    session.commit()
    assert session.connection().exec_driver_sql('PRAGMA foreign_key_check').fetchall() == []
    assert client.get('/api/v1/events/missing/order-items').status_code == 404


def test_csv_and_json_must_agree_before_loading(tmp_path):
    path = tmp_path / 'modified.csv'
    with (ROOT / 'ordenes_2026.csv').open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        fields, rows = reader.fieldnames, list(reader)
    rows[0]['texto'] = 'Otra información'
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fields, delimiter=';')
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match='difieren'):
        load_data(csv_path=path)


def test_unidentified_pages_are_not_assigned_by_sequence():
    assert order_kind({'seccion': 'sin_seccion_explicita'}, {'tipo_contenido': 'sin_titulo_explicito'}) == 'unclassified'
    assert order_kind({'seccion': 'c-PETICIONES O ASUNTOS PARTICULARES.-'}, {'tipo_contenido': 'sin_titulo_explicito'}) == 'session_order'
    assert order_kind({'seccion': 'sin_seccion_explicita'}, {'tipo_contenido': 'orden_del_dia'}) == 'agenda'
