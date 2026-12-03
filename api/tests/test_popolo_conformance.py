from datetime import datetime

import pytest

from app.database.seed_demo import seed_demo
from app.database.import_session_news import import_session_news
from app.database.import_session_orders_2026 import import_session_orders
from app.database.import_ordinances_2026 import import_ordinances
from app.database.audit_popolo import audit
from app.models import Person, Post, Event, VoteEvent, Speech
from app.models.person import PersonCreate
from app.models.membership import MembershipCreate
from app.models.validators import validate_optional_date
from app.services.popolo import serialize, validation_errors, validator, schemas, ENTITY_SCHEMAS


def test_full_documented_dataset_and_extensions_pass_official_schemas(session):
    seed_demo(session, include_examples=False)
    import_session_news(session)
    import_session_orders(session)
    import_ordinances(session)
    session.commit()
    report = audit(session)
    assert report['errors'] == []
    assert report['valid']
    assert sum(report['entities'].values()) == 165
    assert report['extensions']['order_items'] == 740
    assert report['extensions']['order_kinds'] == {'session_order': 504, 'agenda': 170, 'unclassified': 66}
    for entity, name in ENTITY_SCHEMAS.items():
        validator(entity).check_schema(schemas()[name])


def test_types_uris_utc_and_unknown_dates_are_preserved_without_inventing_precision():
    person = serialize('people', Person.model_validate({
        'id': 'p', 'name': 'Nombre', 'image': '/photo.png', 'pronouns': 'ella',
        'birth_date': '1990', 'created_at': datetime(2026, 1, 1),
    }), base_url='https://example.org')
    assert person['image'] == 'https://example.org/photo.png'
    assert person['pronouns'] == ['ella']
    assert person['created_at'] == '2026-01-01T00:00:00+00:00'
    assert person['birth_date'] == '1990'
    assert validation_errors('people', person) == []
    post = serialize('posts', Post.model_validate({'id': 'post', 'label': 'Banca', 'organization_id': 'org', 'other_label': 'Concejal'}))
    assert post['other_label'] == ['Concejal']
    assert validation_errors('posts', post) == []
    event = serialize('events', Event.model_validate({'id': 'event', 'name': 'Sesión', 'attendees': ['p'], 'start_date': '2026-04'}))
    assert event['attendees'] == [{'id': 'p'}]
    assert event['start_date'] == '2026-04'
    assert validation_errors('events', event) == []
    vote = serialize('vote-events', VoteEvent.model_validate({'id': 'vote', 'start_date': '2026-04-22', 'counts': {'yes': 3, 'no': 1}}))
    assert vote['counts'] == [{'option': 'yes', 'value': 3}, {'option': 'no', 'value': 1}]
    assert 'start_date' not in vote
    assert vote['extensions']['legislative']['date_values']['start_date'] == '2026-04-22'
    assert validation_errors('vote-events', vote) == []
    speech = serialize('speeches', Speech.model_validate({'id': 'speech', 'speaker_id': 'p'}))
    assert speech['creator_id'] == 'p' and 'speaker_id' not in speech
    assert validation_errors('speeches', speech) == []


def test_ordinance_summary_is_not_published_as_transcribed_motion_text(session):
    seed_demo(session, include_examples=False)
    import_ordinances(session)
    from app.models import Motion
    motion = session.get(Motion, 'official-ordinance-2026-1681')
    data = serialize('motions', motion)
    assert 'text' not in data and 'date' not in data
    assert data['extensions']['legislative']['document_summary'] == motion.text
    assert data['extensions']['legislative']['document_date'] == motion.date
    assert data['sources'][0]['url'].startswith('https://')
    assert validation_errors('motions', data) == []


def test_feed_validates_nested_sources_and_supports_all_voting_entities(session, client):
    session.add(Person(id='broken', name='Nombre', sources=[{'note': 'Falta el origen'}]))
    session.commit()
    response = client.get('/api/v1/feeds/popolo/people')
    assert response.status_code == 422
    assert response.json()['detail']['errors'][0]['path'] == 'sources/0/url'
    assert client.get('/api/v1/feeds/popolo/votes').status_code == 200
    assert client.get('/api/v1/feeds/popolo/counts').status_code == 200
    assert client.get('/api/v1/feeds/popolo/people?offset=-1').status_code == 422


def test_formats_are_actually_checked_including_nested_refs():
    assert validation_errors('people', {'id': 'p', 'image': '/relative.png'})
    assert validation_errors('motions', {'id': 'm', 'date': '2026-04-22'})
    assert validation_errors('events', {'sources': [{'url': 'not a URI'}]})
    assert validation_errors('posts', {'other_label': None})
    assert validation_errors('people', {'created_at': '2026-01-01T00:00:00'})


def test_partial_dates_are_valid_but_impossible_dates_are_rejected():
    assert PersonCreate(name='Nombre', birth_date='1990').birth_date == '1990'
    assert MembershipCreate(person_id='p', organization_id='o', start_date='2023', end_date='2027').start_date == '2023'
    for value in ['2026-02-30', '2026-13', '0000', '2026-04-31T12:00:00Z']:
        with pytest.raises(ValueError):
            validate_optional_date(value)
    with pytest.raises(ValueError):
        PersonCreate(name='Nombre', birth_date='1990-01-01T00:00:00Z')
