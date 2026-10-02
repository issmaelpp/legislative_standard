from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from app.db import get_session
from app.models.area import Area
from app.models.organization import Organization
from app.models.person import Person
from app.models.post import Post
from app.models.membership import Membership
from app.models.motion import Motion
from app.models.event import Event
from app.models.vote_event import VoteEvent
from app.models.speech import Speech

router = APIRouter(prefix="/feeds", tags=["Open Data Feeds"])

ENTITY_MODEL = {
    "people": Person,
    "organizations": Organization,
    "areas": Area,
    "posts": Post,
    "memberships": Membership,
    "motions": Motion,
    "events": Event,
    "vote-events": VoteEvent,
    "speeches": Speech,
}


def _serialize(obj):
    if hasattr(obj, "model_dump"):
        data = obj.model_dump()
    elif hasattr(obj, "__dict__"):
        data = {k: v for k, v in obj.__dict__.items() if not k.startswith("_")}
    else:
        data = obj

    if isinstance(data, dict):
        result = {}
        for k, v in data.items():
            if isinstance(v, datetime):
                result[k] = v.isoformat()
            elif hasattr(v, "value"):
                result[k] = v.value
            elif isinstance(v, (list, dict)):
                result[k] = _serialize(v)
            else:
                result[k] = v
        return result
    if isinstance(data, list):
        return [_serialize(item) for item in data]
    return data


@router.get("/popolo/{entity}")
def popolo_feed(
    entity: str,
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session),
):
    model = ENTITY_MODEL.get(entity)
    if not model:
        from fastapi import HTTPException
        valid = ", ".join(ENTITY_MODEL.keys())
        raise HTTPException(404, detail=f"Unknown entity '{entity}'. Valid: {valid}")

    stmt = select(model).offset(offset).limit(limit)
    items = session.exec(stmt).all()

    results = [_serialize(item) for item in items]

    total_stmt = select(model)
    count = len(session.exec(total_stmt).all())

    return {
        "meta": {
            "updated_at": datetime.utcnow().isoformat() + "Z",
            "count": count,
            "offset": offset,
            "limit": limit,
        },
        "results": results,
    }
