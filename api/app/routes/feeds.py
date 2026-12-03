from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from sqlalchemy import func

from app.db import get_session
from app.models import (
    Area, Organization, Person, Post, Membership, Motion, Event,
    VoteEvent, Vote, Count, Speech, SessionOrderItem,
)
from app.services.popolo import serialize, json_value, validation_errors, ENTITY_SCHEMAS, schemas

router = APIRouter(prefix='/feeds', tags=['Open Data Feeds'])
ENTITY_MODEL = {
    'people': Person, 'organizations': Organization, 'areas': Area,
    'posts': Post, 'memberships': Membership, 'motions': Motion,
    'events': Event, 'vote-events': VoteEvent, 'votes': Vote,
    'counts': Count, 'speeches': Speech,
}
_serialize = json_value


def feed_records(session, entity, items):
    orders = {}
    if entity == 'events' and items:
        for block in session.exec(select(SessionOrderItem).where(
            SessionOrderItem.event_id.in_([item.id for item in items])
        ).order_by(SessionOrderItem.position)).all():
            orders.setdefault(block.event_id, []).append(block)
    return [serialize(entity, item, order_items=orders.get(item.id, []) if entity == 'events' else None)
            for item in items]


@router.get('/popolo/{entity}')
def popolo_feed(
    entity: str,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    session: Session = Depends(get_session),
):
    model = ENTITY_MODEL.get(entity)
    if not model:
        raise HTTPException(404, detail=f"Unknown entity '{entity}'. Valid: {', '.join(ENTITY_MODEL)}")
    items = session.exec(select(model).order_by(model.id).offset(offset).limit(limit)).all()
    results = feed_records(session, entity, items)
    for item in results:
        errors = validation_errors(entity, item)
        if errors:
            raise HTTPException(422, detail={'message': 'El registro no cumple el esquema Popolo',
                                            'id': item.get('id'), 'errors': errors})
    count = session.exec(select(func.count()).select_from(model)).one()
    return {
        'meta': {
            'updated_at': datetime.now(timezone.utc).isoformat(), 'count': count,
            'offset': offset, 'limit': limit,
            'schema': schemas()[ENTITY_SCHEMAS[entity]]['id'],
            'extensions': 'legislative-standard',
        },
        'results': results,
    }
