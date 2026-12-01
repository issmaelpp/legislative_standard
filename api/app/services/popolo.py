"""Serialización Popolo y validación offline contra los esquemas oficiales."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin

from jsonschema import Draft3Validator, Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from app.data_paths import SCHEMAS_DIR
from app.config import settings
from app.models.validators import validate_optional_date

SCHEMA_DIR = SCHEMAS_DIR / 'popolo'
ENTITY_SCHEMAS = {
    'people': 'person', 'organizations': 'organization', 'memberships': 'membership',
    'posts': 'post', 'areas': 'area', 'events': 'event', 'motions': 'motion',
    'vote-events': 'vote_event', 'votes': 'vote', 'counts': 'count', 'speeches': 'speech',
}
FORMATS = FormatChecker()


@lru_cache
def schemas():
    manifest = json.loads((SCHEMA_DIR / 'manifest.json').read_text())
    for name, entry in manifest['schemas'].items():
        if hashlib.sha256((SCHEMA_DIR / name).read_bytes()).hexdigest() != entry['sha256']:
            raise RuntimeError('El esquema Popolo difiere de la versión auditada: ' + name)
    return {Path(name).stem: json.loads((SCHEMA_DIR / name).read_text())
            for name in manifest['schemas']}


@lru_cache
def registry():
    return Registry().with_resources(
        (schema['id'].rstrip('#'), Resource.from_contents(schema))
        for schema in schemas().values()
    )


@lru_cache
def validator(entity):
    return Draft3Validator(schemas()[ENTITY_SCHEMAS[entity]], registry=registry(), format_checker=FORMATS)


@lru_cache
def extension_validator():
    return Draft202012Validator(json.loads((SCHEMA_DIR.parent / 'legislative-extensions.json').read_text()))


def json_value(value):
    if hasattr(value, 'model_dump'):
        return json_value(value.model_dump())
    if isinstance(value, datetime):
        # Las marcas de TimestampsMixin se generan en UTC; SQLite pierde el offset.
        return (value if value.tzinfo else value.replace(tzinfo=timezone.utc)).isoformat()
    if isinstance(value, dict):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_value(item) for item in value]
    if hasattr(value, 'value'):
        return value.value
    return value


def serialize(entity, record, *, order_items=None, base_url=None):
    data = json_value(record)
    local = {}
    base_url = (base_url or settings.FRONTEND_URL).rstrip('/') + '/'
    if entity == 'speeches':
        data['creator_id'] = data.pop('speaker_id', None)
    if entity == 'votes' and isinstance(data.get('group'), str):
        # El campo operativo es una etiqueta; Popolo espera aquí una Organization.
        local['group_label'] = data.pop('group')
    if entity == 'people' and isinstance(data.get('pronouns'), str):
        data['pronouns'] = [data['pronouns']] if data['pronouns'].strip() else []
    if entity == 'posts':
        labels = data.get('other_label')
        if isinstance(labels, str):
            data['other_label'] = [labels] if labels.strip() else []
        elif labels is None:
            data.pop('other_label', None)
    if entity == 'events':
        data['attendees'] = [{'id': item} if isinstance(item, str) else item
                             for item in data.get('attendees', [])]
        if order_items is not None:
            local['order_items'] = json_value(order_items)
    if entity == 'vote-events':
        counts = data.get('counts')
        if isinstance(counts, dict):
            data['counts'] = [{'option': option, 'value': value} for option, value in counts.items()]
        elif counts is None:
            data.pop('counts', None)
        if data.get('group_results') is None:
            data.pop('group_results', None)
    if entity == 'motions' and any(s.get('kind') == 'official_ordinance_pdf' for s in data.get('sources', [])):
        # El catálogo contiene una síntesis editorial, no el articulado propuesto.
        local['document_summary'] = data.pop('text', None)
        local['document_date'] = data.pop('date', None)
        local['record_kind'] = 'published_ordinance'
    for field in ('image', 'audio', 'video'):
        value = data.get(field)
        if isinstance(value, str) and value.startswith('/'):
            data[field] = urljoin(base_url, value)
    properties = schemas()[ENTITY_SCHEMAS[entity]]['properties']
    # No fabricar una hora/zona horaria cuando solo se conoce el día o el año.
    for field, schema in properties.items():
        if schema.get('format') == 'date-time' and data.get(field) is not None:
            if not FORMATS.conforms(data[field], 'date-time'):
                try:
                    validate_optional_date(data[field])
                except ValueError:
                    continue  # Mantener el valor inválido para informar el error de esquema.
                local.setdefault('date_values', {})[field] = data.pop(field)
    core = {}
    for key, value in data.items():
        if key in properties:
            core[key] = value
        else:
            local[key] = value
    if local:
        core['extensions'] = {'legislative': local}
    return core


def validation_errors(entity, data):
    errors = list(validator(entity).iter_errors(data)) + list(extension_validator().iter_errors(data))
    result = [{'path': '/'.join(map(str, error.absolute_path)), 'message': error.message} for error in errors]
    for field in ('birth_date', 'death_date', 'founding_date', 'dissolution_date', 'start_date', 'end_date', 'date'):
        if data.get(field) is not None:
            try:
                validate_optional_date(data[field])
            except ValueError as error:
                result.append({'path': field, 'message': str(error)})
    return result
