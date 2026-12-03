"""Audita todos los feeds, sus relaciones y las extensiones sin modificar la base."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

from sqlmodel import Session, select

from app.db import engine
from app.data_paths import REPORTS_DIR
from app.models import SessionOrderItem
from app.routes.feeds import ENTITY_MODEL, feed_records
from app.services.popolo import validation_errors, SCHEMA_DIR

# Incluye relaciones que todavía no son FK en el modelo operativo.
RELATIONS = {
    'person_id': 'people', 'organization_id': 'organizations', 'post_id': 'posts',
    'on_behalf_of_id': 'organizations', 'area_id': 'areas', 'creator_id': 'people',
    'motion_id': 'motions', 'legislative_session_id': 'events', 'event_id': 'events',
    'vote_event_id': 'vote-events', 'voter_id': 'people', 'pair_id': 'people', 'audience_id': 'people',
}


def audit(session):
    all_items = {entity: session.exec(select(model).order_by(model.id)).all()
                 for entity, model in ENTITY_MODEL.items()}
    ids = {entity: {item.id for item in items} for entity, items in all_items.items()}
    report = {
        'checked_at': datetime.now(timezone.utc).isoformat(),
        'scope': 'Resultados de /api/v1/feeds/popolo/{entity}; API operativa y CSV son formatos locales distintos.',
        'upstream_revision': json.loads((SCHEMA_DIR / 'manifest.json').read_text())['revision'],
        'entities': {}, 'extensions': {}, 'errors': [],
    }
    blocks = []
    for entity, items in all_items.items():
        results = feed_records(session, entity, items)
        report['entities'][entity] = len(results)
        for record in results:
            errors = validation_errors(entity, record)
            for field, target in RELATIONS.items():
                value = record.get(field)
                if value is not None and value not in ids[target]:
                    errors.append({'path': field, 'message': 'Referencia inexistente: ' + str(value)})
            if record.get('parent_id') and record['parent_id'] not in ids[entity]:
                errors.append({'path': 'parent_id', 'message': 'Referencia al padre inexistente'})
            if entity == 'memberships' and (not record.get('person_id') or not record.get('organization_id')):
                errors.append({'path': '', 'message': 'La membresía requiere persona y organización'})
            if entity == 'events':
                for attendee in record.get('attendees', []):
                    if attendee.get('id') not in ids['people']:
                        errors.append({'path': 'attendees', 'message': 'Persona asistente inexistente'})
                for block in record.get('extensions', {}).get('legislative', {}).get('order_items', []):
                    blocks.append(block)
                    if block['event_id'] != record['id']:
                        errors.append({'path': 'extensions/legislative/order_items', 'message': 'Bloque asociado a otra sesión'})
            report['errors'].extend({'entity': entity, 'id': record.get('id'), **error} for error in errors)
    original_ids = {block.id for block in session.exec(select(SessionOrderItem)).all()}
    if {block['id'] for block in blocks} != original_ids or len(blocks) != len(original_ids):
        report['errors'].append({'entity': 'events', 'message': 'Se perdieron o duplicaron bloques en la exportación'})
    report['extensions']['order_items'] = len(blocks)
    report['extensions']['order_kinds'] = dict(Counter(block['order_kind'] for block in blocks))
    report['valid'] = not report['errors']
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=REPORTS_DIR / 'popolo-audit.json')
    args = parser.parse_args()
    engine.echo = False
    with Session(engine) as session:
        report = audit(session)
    text = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text)
    raise SystemExit(0 if report['valid'] else 1)


if __name__ == '__main__':
    main()
