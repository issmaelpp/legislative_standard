from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.event import Event, EventCreate, EventRead, EventPatch
from app.models.organization import Organization
from app.models.session_order_item import SessionOrderItem, SessionOrderItemRead
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("/{event_id}/order-items", response_model=List[SessionOrderItemRead])
def read_session_order_items(
    event_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    if session.get(Event, event_id) is None:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return session.exec(select(SessionOrderItem).where(
        SessionOrderItem.event_id == event_id
    ).order_by(SessionOrderItem.position)).all()


@router.get("/", response_model=List[EventRead])
def read_events(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    organization_id: Optional[str] = None,
    classification: Optional[str] = None,
    status: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    """Listar eventos con filtros opcionales."""
    statement = select(Event)
    if organization_id:
        statement = statement.where(Event.organization_id == organization_id)
    if classification:
        statement = statement.where(Event.classification == classification)
    if status:
        statement = statement.where(Event.status == status)
    statement = statement.offset(offset).limit(limit)
    events = session.exec(statement).all()
    return events


@router.get("/{event_id}", response_model=EventRead)
def read_event(event_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    """Obtener un evento por ID."""
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID '{event_id}' not found"
        )
    return event


@router.get("/by-slug/{slug}", response_model=EventRead)
def read_event_by_slug(slug: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    """Obtener un evento por slug."""
    event = session.exec(select(Event).where(Event.slug == slug)).first()
    if not event:
        event = session.get(Event, slug)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with slug '{slug}' not found"
        )
    return event


@router.post("/", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    """Crear un nuevo evento."""
    # Validar organización si se proporciona
    if event.organization_id:
        org = session.get(Organization, event.organization_id)
        if not org:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with ID '{event.organization_id}' does not exist"
            )
    
    # Validar parent_id si se proporciona
    if event.parent_id:
        parent = session.get(Event, event.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent Event with ID '{event.parent_id}' does not exist"
            )
    
    db_event = Event.model_validate(event)
    if not db_event.id:
        db_event.id = f"event-{uuid.uuid4().hex[:12]}"
    
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event


@router.put("/{event_id}", response_model=EventRead)
def update_event(
    event_id: str,
    event_data: EventCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    """Actualizar un evento completamente."""
    db_event = session.get(Event, event_id)
    if not db_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID '{event_id}' not found"
        )
    
    update_data = event_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_event, key, value)
    
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event


@router.patch("/{event_id}", response_model=EventRead)
def patch_event(
    event_id: str,
    event_data: EventPatch,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    """Actualizar parcialmente un evento."""
    db_event = session.get(Event, event_id)
    if not db_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID '{event_id}' not found"
        )

    update_data = event_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_event, key, value)
    
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    """Eliminar un evento."""
    db_event = session.get(Event, event_id)
    if not db_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID '{event_id}' not found"
        )
    session.delete(db_event)
    session.commit()
    return None
