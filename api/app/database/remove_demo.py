"""Retira ejemplos identificados, preservando los registros documentales y sus IDs."""
import json
import sqlite3
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlmodel import SQLModel, Session

from app.data_paths import BACKUPS_DIR
from app.config import settings
from app.db import engine
import app.models  # Registra las tablas.

TEST_USERS = {
    'legislador1@concejo.org': 'Carlos Diputado Gomez',
    'legislador2@concejo.org': 'Maria Concejal Lopez',
    'legislador3@concejo.org': 'Juan Edil Martinez',
    'editor1@concejo.org': 'Ana Editora Fernandez',
    'editor2@concejo.org': 'Pedro Redactor Diaz',
    'ciudadano1@email.com': 'Laura Vecina Rodriguez',
    'ciudadano2@email.com': 'Roberto Publico Sanchez',
}
TEXT_FIELDS = {'name', 'description', 'text', 'note', 'title', 'identifier', 'label',
               'tracking_number', 'content', 'rendered_text', 'justification',
               'comment', 'change_summary', 'internal_notes', 'resolution_text'}


def marked(value):
    return isinstance(value, str) and any(marker in value for marker in (
        '[DEMO]', 'DEMO-', 'Ejemplo simulado para demostración'))


def clean_sources(sources):
    result = []
    for source in sources or []:
        if marked(source.get('note', '')):
            continue
        source = dict(source)
        if source.get('related_data') == 'demo':
            source['related_data'] = 'not_imported'
        result.append(source)
    return result


def remove_demo(session):
    tables = list(SQLModel.metadata.sorted_tables)
    rows = {table.name: [dict(row) for row in session.execute(select(table)).mappings()]
            for table in tables}
    removed = {table.name: set() for table in tables}
    changes = {table.name: {} for table in tables}
    for table in tables:
        for row in rows[table.name]:
            record_id = row['id']
            if table.name == 'user':
                is_demo = (row.get('full_name') == TEST_USERS.get(row.get('email'))
                           and row.get('email') in TEST_USERS and not row.get('is_superuser'))
            elif table.name == 'organization':
                # Las instituciones y comisiones son reales; solo el quórum era ficticio.
                is_demo = marked(row.get('name'))
            elif table.name == 'event':
                is_demo = marked(row.get('name'))
            elif table.name == 'session_order_item':
                is_demo = False  # Transcripciones documentales del usuario.
            else:
                is_demo = any(marked(row.get(field)) for field in TEXT_FIELDS)
                is_demo |= any(marked(source.get('note')) for source in row.get('sources', []) or [])
            if is_demo:
                removed[table.name].add(record_id)
                continue
            fields = {}
            if 'sources' in row:
                sources = clean_sources(row['sources'])
                if sources != row['sources']:
                    fields['sources'] = sources
            if table.name in {'event', 'organization'} and marked(row.get('description')):
                fields['description'] = row['description'].split('[DEMO]', 1)[0].strip() or None
                if table.name == 'organization':
                    fields['quorum_threshold'] = None
                else:
                    fields['quorum_achieved'] = None
                    fields['members_present_at_opening'] = None
            if fields:
                changes[table.name][record_id] = fields

    # Incluye documentos y versiones cuyo padre obligatorio sea un ejemplo.
    changed = True
    while changed:
        changed = False
        for table in tables:
            for row in rows[table.name]:
                if row['id'] in removed[table.name]:
                    continue
                for fk in table.foreign_keys:
                    if not fk.parent.nullable and row[fk.parent.name] in removed[fk.column.table.name]:
                        removed[table.name].add(row['id'])
                        changed = True
                        break
    # Desvincula las referencias opcionales de registros reales antes de borrar.
    for table in tables:
        for row in rows[table.name]:
            if row['id'] in removed[table.name]:
                continue
            fields = changes[table.name].get(row['id'], {}).copy()
            for fk in table.foreign_keys:
                if fk.parent.nullable and row[fk.parent.name] in removed[fk.column.table.name]:
                    fields[fk.parent.name] = None
            if fields:
                session.execute(update(table).where(table.c.id == row['id']).values(**fields))
                changes[table.name][row['id']] = fields
    for table in reversed(tables):
        if removed[table.name]:
            session.execute(delete(table).where(table.c.id.in_(removed[table.name])))
    session.expire_all()
    return {
        'removed': {name: len(ids) for name, ids in removed.items() if ids},
        'cleaned': {name: len([key for key in records if key not in removed[name]])
                    for name, records in changes.items()
                    if any(key not in removed[name] for key in records)},
    }


def main():
    if settings.ENVIRONMENT != 'development' or not settings.DATABASE_URL.startswith('sqlite:'):
        raise SystemExit('La limpieza requiere development y SQLite local')
    engine.echo = False
    path = BACKUPS_DIR / ('before-remove-demo-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.db')
    path.parent.mkdir(exist_ok=True)
    with engine.connect() as connection, sqlite3.connect(path) as backup:
        connection.connection.driver_connection.backup(backup)
    path.chmod(0o600)
    with Session(engine) as session:
        result = remove_demo(session)
        if session.connection().exec_driver_sql('PRAGMA foreign_key_check').fetchall():
            raise RuntimeError('La limpieza no pasó la verificación de integridad')
        session.commit()
    print(json.dumps(result, ensure_ascii=False))
    print('Respaldo: ' + str(path))


if __name__ == '__main__':
    main()
