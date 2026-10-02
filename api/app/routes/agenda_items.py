from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.agenda_item import AgendaItem, AgendaItemCreate, AgendaItemRead
from app.models.event import Event
from app.models.motion import Motion
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/agenda-items", tags=["Agenda Items"])


@router.get("/", response_model=List[AgendaItemRead])
def read_agenda_items(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    event_id: Optional[str] = None,
    classification: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(AgendaItem).order_by(AgendaItem.order)
    if event_id:
        statement = statement.where(AgendaItem.event_id == event_id)
    if classification:
        statement = statement.where(AgendaItem.classification == classification)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/{item_id}", response_model=AgendaItemRead)
def read_agenda_item(
    item_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    item = session.get(AgendaItem, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AgendaItem with ID '{item_id}' not found"
        )
    return item


@router.post("/", response_model=AgendaItemRead, status_code=status.HTTP_201_CREATED)
def create_agenda_item(
    item: AgendaItemCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    event = session.get(Event, item.event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event with ID '{item.event_id}' does not exist"
        )
    if item.motion_id:
        motion = session.get(Motion, item.motion_id)
        if not motion:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Motion with ID '{item.motion_id}' does not exist"
            )

    db_item = AgendaItem.model_validate(item)
    if not db_item.id:
        db_item.id = f"ai-{uuid.uuid4().hex[:12]}"

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.put("/{item_id}", response_model=AgendaItemRead)
def update_agenda_item(
    item_id: str,
    item_data: AgendaItemCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_item = session.get(AgendaItem, item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AgendaItem with ID '{item_id}' not found"
        )

    update_data = item_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_item, key, value)

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agenda_item(
    item_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_item = session.get(AgendaItem, item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AgendaItem with ID '{item_id}' not found"
        )
    session.delete(db_item)
    session.commit()
    return None
