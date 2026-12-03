"""Carga idempotente de los órdenes OCR conservados en data/sources/."""
import csv
import hashlib
import json
import re
import sqlite3
from datetime import date, datetime

from sqlmodel import Session, select

from app.data_paths import SOURCES_DIR, BACKUPS_DIR
from app.config import settings
from app.db import engine
from app.models import Event, Organization, SessionOrderItem

ROOT = SOURCES_DIR
COUNCIL = 'demo-org-concejo'
SOURCE_KIND = 'session_orders_2026'


def roman(number):
    result = ''
    for value, symbol in [(10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]:
        while number >= value:
            result += symbol
            number -= value
    return result


def load_data(json_path=ROOT / 'ordenes_2026.json', csv_path=ROOT / 'ordenes_2026.csv'):
    data = json.loads(json_path.read_text(encoding='utf-8'))
    if data['anio'] != 2026:
        raise ValueError('El archivo debe corresponder a 2026')
    with csv_path.open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file, delimiter=';'))
    expected = {}
    images = {image['id']: image for image in data['imagenes']}
    sessions = set()
    for item in data['sesiones']:
        if item['id'] in sessions or item['tipo'] != 'ordinaria' or date.fromisoformat(item['fecha']).year != 2026:
            raise ValueError('Sesión repetida, fecha inválida o tipo no compatible')
        sessions.add(item['id'])
        for block in item['asuntos']:
            key = (item['id'], block['id'])
            if key in expected or block['imagen_id'] not in images or not block['texto'].strip():
                raise ValueError('Bloque repetido, sin imagen o sin texto')
            image = images[block['imagen_id']]
            if image['sesion_numero'] != item['numero'] or image['fecha'] != item['fecha']:
                raise ValueError('Imagen asociada a otra sesión')
            expected[key] = (item, block, image)
    seen = set()
    for row in rows:
        key = (row['sesion_id'], row['asunto_id'])
        if key not in expected or key in seen:
            raise ValueError('CSV y JSON difieren en sus bloques')
        item, block, image = expected[key]
        comparisons = {
            'fecha': item['fecha'], 'sesion_numero': str(item['numero']),
            'tipo_sesion': item['tipo'], 'imagen_origen': image['archivo'],
            **{key: str(block.get(key) or '') for key in (
                'seccion', 'comision', 'expediente', 'despacho', 'tipo_asunto', 'texto', 'imagen_id', 'estado_revision')},
            'es_fragmento': str(block['es_fragmento']),
        }
        if any(row[key] != value for key, value in comparisons.items()):
            raise ValueError(f'CSV y JSON difieren en {key}')
        seen.add(key)
    if seen != set(expected) or len(expected) != data['resumen']['bloques'] or len(sessions) != data['resumen']['sesiones']:
        raise ValueError('Cantidad de sesiones o bloques inconsistente')
    return data


def order_kind(block, image):
    section = block['seccion']
    if section == 'orden_del_dia':
        return 'agenda'
    if section == 'orden_de_la_sesion':
        return 'session_order'
    if image['tipo_contenido'] in ('orden_del_dia', 'orden_de_la_sesion'):
        return 'agenda' if image['tipo_contenido'] == 'orden_del_dia' else 'session_order'
    # Los encabezados numerados y los apartados a-e pertenecen al orden de sesión.
    if re.match(r'^(?:[1-3]\)|[a-e]-|[a-e]\s*-)', section):
        return 'session_order'
    return 'unclassified'


def import_session_orders(session, data=None):
    data = load_data() if data is None else data
    if session.get(Organization, COUNCIL) is None:
        raise ValueError('No se encontró la institución del Concejo')
    images = {image['id']: image for image in data['imagenes']}
    events = session.exec(select(Event).where(Event.organization_id == COUNCIL)).all()
    result = dict(sessions_created=0, sessions_updated=0, blocks_created=0, blocks_updated=0)
    plan = []
    # Resolver todas las correspondencias antes de escribir; no unir sesiones ambiguas.
    for item in data['sesiones']:
        number = roman(item['numero'])
        candidates = [event for event in events if (
            (event.start_date or '').startswith('2026-') and event.classification == 'ordinary_session'
            and '[DEMO]' not in event.name and event.id != 'demo-session-upcoming'
            and (event.start_date[:10] == item['fecha'] or re.match(rf'^{number}[°º]?\s+Sesión', event.name, re.I))
        )]
        if len(candidates) > 1:
            raise ValueError(f'Hay varias sesiones candidatas para {item["id"]}')
        plan.append((item, candidates[0] if candidates else None))
    for item, event in plan:
        created = event is None
        if created:
            event = Event.model_validate({
                'id': 'orders-' + item['id'], 'slug': 'sesion-' + item['id'],
                'name': f'{roman(item["numero"])}° Sesión Ordinaria',
                'start_date': item['fecha'], 'classification': 'ordinary_session',
                'organization_id': COUNCIL,
                'description': 'Sesión documentada en los órdenes de 2026 proporcionados. Texto OCR pendiente de cotejo integral.',
            })
            session.add(event)
            result['sessions_created'] += 1
        previous = next((s for s in event.sources if s.get('kind') == SOURCE_KIND), {})
        source = {
            'kind': SOURCE_KIND, 'session_id': item['id'], 'number': item['numero'],
            'url': 'urn:sha256:' + hashlib.sha256((ROOT / 'ordenes_2026.json').read_bytes()).hexdigest(),
            'files': ['ordenes_2026.json', 'ordenes_2026.csv'],
            'scope': data['alcance'], 'method': data['metodo'], 'warnings': data['advertencias'],
            'observations': item.get('observaciones', []), 'images': item['imagenes'],
        }
        if previous.get('date_discrepancy'):
            source['date_discrepancy'] = previous['date_discrepancy']
        if event.start_date != item['fecha']:
            source['date_discrepancy'] = {'previous_date': event.start_date, 'imported_date': item['fecha']}
        sources = [s for s in event.sources if s.get('kind') != SOURCE_KIND] + [source]
        changed = event.sources != sources or event.start_date != item['fecha']
        event.sources = sources
        event.start_date = item['fecha']
        result['sessions_updated'] += int(changed and not created)
        session.flush()
        for position, block in enumerate(item['asuntos'], 1):
            image = images[block['imagen_id']]
            fields = dict(
                event_id=event.id, position=position, order_kind=order_kind(block, image),
                section=block['seccion'], text=block['texto'], committee=block['comision'],
                expediente=block['expediente'], despacho=block['despacho'], item_type=block['tipo_asunto'],
                is_fragment=block['es_fragmento'], review_status=block['estado_revision'],
                source={'block': block, 'image_id': image['id'], 'image_file': image['archivo'],
                        'image_sha256': image['sha256'], 'image_type': image['tipo_contenido'],
                        'observations': image.get('observaciones', [])},
            )
            record_id = f'orders-{item["id"]}-{block["id"]}'
            record = session.get(SessionOrderItem, record_id)
            if record is None:
                session.add(SessionOrderItem.model_validate({'id': record_id, **fields}))
                result['blocks_created'] += 1
            else:
                changed = False
                for key, value in fields.items():
                    if getattr(record, key) != value:
                        setattr(record, key, value)
                        changed = True
                result['blocks_updated'] += int(changed)
    session.flush()
    return result


def main():
    if settings.ENVIRONMENT != 'development' or not settings.DATABASE_URL.startswith('sqlite:'):
        raise SystemExit('La carga requiere development y SQLite local')
    data = load_data()
    engine.echo = False
    backup_path = BACKUPS_DIR / ('before-session-orders-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.db')
    backup_path.parent.mkdir(exist_ok=True)
    with engine.connect() as connection, sqlite3.connect(backup_path) as backup:
        connection.connection.driver_connection.backup(backup)
    backup_path.chmod(0o600)
    # Tabla nueva: no altera ni elimina las tablas y relaciones existentes.
    SessionOrderItem.__table__.create(engine, checkfirst=True)
    with Session(engine) as session:
        result = import_session_orders(session, data)
        session.commit()
    print(json.dumps(result, ensure_ascii=False))
    print('Respaldo: ' + str(backup_path))


if __name__ == '__main__':
    main()
