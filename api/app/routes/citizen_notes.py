from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlmodel import Session, select, func
from typing import List, Optional
from datetime import datetime
import uuid

from app.db import get_session
from app.models.citizen_note import (
    CitizenNote, CitizenNoteCreate, CitizenNoteRead, CitizenNotePatch,
    CitizenNoteTrackingRead,
)
from sqlalchemy.exc import IntegrityError
from app.models.organization import Organization
from app.models.person import Person
from app.models.motion import Motion
from app.models.event import Event
from app.models.agenda_item import AgendaItem
from app.dependencies.auth import require_permission, require_staff
from app.models.user import Permission, User, Role
from app.core.limiter import limiter
from app.config import settings
from app.models.citizen_note_history import (
    CitizenNoteStatusHistory,
    CitizenNoteStatusHistoryRead,
    CitizenNoteTimelineEntry,
)
from app.models.enums import CitizenNoteStatus

router = APIRouter(prefix="/notas", tags=["Citizen Notes"])


def _generate_tracking_number(session: Session) -> str:
    year = datetime.now().strftime("%Y")
    pattern = f"NOTA-{year}-%"
    count = session.exec(
        select(func.count(CitizenNote.id)).where(
            CitizenNote.tracking_number.like(pattern)
        )
    ).one()
    next_number = count + 1
    return f"NOTA-{year}-{next_number:04d}"


VALID_STATUS_TRANSITIONS: dict[str, list[str]] = {
    "received": ["in_presidency"],
    "in_presidency": ["in_secretariat"],
    "in_secretariat": ["in_agenda", "archived"],
    "in_agenda": ["in_session"],
    "in_session": ["in_committee", "in_voting"],
    "in_committee": ["dispatched"],
    "dispatched": ["in_voting"],
    "in_voting": ["resolved", "rejected"],
    "resolved": ["derived_to_dem", "archived"],
    "derived_to_dem": ["completed", "archived"],
    "rejected": ["archived"],
    "archived": [],
    "completed": [],
}


def _record_status_history(
    session: Session,
    note_id: str,
    status: str,
    changed_by_id: str | None = None,
    comment: str | None = None,
):
    entry = CitizenNoteStatusHistory(
        id=f"csh-{uuid.uuid4().hex[:12]}",
        note_id=note_id,
        status=status,
        changed_by_id=changed_by_id,
        comment=comment,
    )
    session.add(entry)


def _sv(status):
    return status.value if hasattr(status, 'value') else str(status)


def _validate_and_record_transition(
    session: Session,
    note_id: str,
    old_status: str | None,
    new_status: str,
    current_user: User | None,
    force: bool = False,
):
    old_sv = _sv(old_status) if old_status else None
    new_sv = _sv(new_status)
    valid_next = VALID_STATUS_TRANSITIONS.get(old_sv or str(old_status), [])
    if not force and new_sv not in valid_next:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Transicion invalida: de '{old_sv}' a '{new_sv}' no esta permitida"
        )
    _record_status_history(session, note_id, new_sv, current_user.id if current_user else None)


@router.get("/tracking/{tracking_number}", response_model=CitizenNoteTrackingRead)
@limiter.limit(settings.RATE_LIMIT_TRACKING)
def get_note_by_tracking(
    tracking_number: str,
    request: Request,
    session: Session = Depends(get_session),
):
    """Consulta publica de estado de una nota por su numero de tracking. Sin autenticacion."""
    statement = select(CitizenNote).where(CitizenNote.tracking_number == tracking_number)
    note = session.exec(statement).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontro una nota con el numero de tracking '{tracking_number}'"
        )
    history = session.exec(
        select(CitizenNoteStatusHistory)
        .where(CitizenNoteStatusHistory.note_id == note.id)
        .order_by(CitizenNoteStatusHistory.changed_at.asc())
    ).all()
    timeline = [
        {"status": _sv(h.status), "changed_at": h.changed_at.isoformat()}
        for h in history
    ]
    return {
        "tracking_number": note.tracking_number,
        "status": note.status,
        "text": note.text,
        "is_urgent": note.is_urgent,
        "received_at": note.received_at,
        "resolution_text": note.resolution_text,
        "resolution_date": note.resolution_date,
        "derived_to_dem": note.derived_to_dem,
        "timeline": timeline,
    }


@router.get("/", response_model=List[CitizenNoteRead])
def read_citizen_notes(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    status: Optional[str] = None,
    tracking_number: Optional[str] = None,
    citizen_name: Optional[str] = None,
    is_urgent: Optional[bool] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    motion_id: Optional[str] = None,
    event_id: Optional[str] = None,
    committee_organization_id: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_staff),
):
    """Listar notas ciudadanas con filtros opcionales."""
    statement = select(CitizenNote)
    if status:
        statement = statement.where(CitizenNote.status == status)
    if tracking_number:
        statement = statement.where(CitizenNote.tracking_number.contains(tracking_number))
    if citizen_name:
        statement = statement.where(CitizenNote.citizen_name.contains(citizen_name))
    if is_urgent is not None:
        statement = statement.where(CitizenNote.is_urgent == is_urgent)
    if date_from:
        statement = statement.where(CitizenNote.received_at >= date_from)
    if date_to:
        statement = statement.where(CitizenNote.received_at <= date_to)
    if motion_id:
        statement = statement.where(CitizenNote.motion_id == motion_id)
    if event_id:
        statement = statement.where(CitizenNote.event_id == event_id)
    if committee_organization_id:
        statement = statement.where(CitizenNote.committee_organization_id == committee_organization_id)
    statement = statement.offset(offset).limit(limit)
    notes = session.exec(statement).all()
    return notes


@router.get("/{note_id}", response_model=CitizenNoteRead)
def read_citizen_note(
    note_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_staff),
):
    """Obtener una nota ciudadana por ID."""
    note = session.get(CitizenNote, note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CitizenNote with ID '{note_id}' not found"
        )
    return note


@router.post("/", response_model=CitizenNoteRead, status_code=status.HTTP_201_CREATED)
def create_citizen_note(
    note: CitizenNoteCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE)),
):
    """Crear una nueva nota ciudadana. Autogenera tracking_number."""
    org = session.get(Organization, note.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{note.organization_id}' does not exist"
        )
    if note.received_by_id:
        person = session.get(Person, note.received_by_id)
        if not person:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person with ID '{note.received_by_id}' does not exist"
            )
    if note.motion_id:
        motion = session.get(Motion, note.motion_id)
        if not motion:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Motion with ID '{note.motion_id}' does not exist"
            )
    if note.event_id:
        event = session.get(Event, note.event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Event with ID '{note.event_id}' does not exist"
            )
    if note.agenda_item_id:
        ai = session.get(AgendaItem, note.agenda_item_id)
        if not ai:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"AgendaItem with ID '{note.agenda_item_id}' does not exist"
            )
    if note.committee_organization_id:
        comm = session.get(Organization, note.committee_organization_id)
        if not comm:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with ID '{note.committee_organization_id}' does not exist"
            )

    note_dict = note.model_dump()
    if not note_dict.get("id"):
        note_dict["id"] = f"note-{uuid.uuid4().hex[:12]}"
    if not note_dict.get("tracking_number"):
        note_dict["tracking_number"] = _generate_tracking_number(session)

    db_note = CitizenNote(**note_dict)
    session.add(db_note)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El numero de tracking '{note_dict['tracking_number']}' ya existe"
        )
    session.refresh(db_note)
    _record_status_history(session, db_note.id, _sv(db_note.status))
    return db_note


@router.put("/{note_id}", response_model=CitizenNoteRead)
def update_citizen_note(
    note_id: str,
    note_data: CitizenNoteCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
):
    """Actualizar completamente una nota ciudadana."""
    db_note = session.get(CitizenNote, note_id)
    if not db_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CitizenNote with ID '{note_id}' not found"
        )

    old_status = db_note.status
    update_data = note_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_note, key, value)
    new_status = db_note.status

    if _sv(old_status) != _sv(new_status):
        _validate_and_record_transition(session, note_id, old_status, new_status, None)

    session.add(db_note)
    session.commit()
    session.refresh(db_note)
    return db_note


@router.patch("/{note_id}", response_model=CitizenNoteRead)
def patch_citizen_note(
    note_id: str,
    note_data: CitizenNotePatch,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
):
    """Actualizar parcialmente una nota ciudadana (ej. cambio de estado)."""
    db_note = session.get(CitizenNote, note_id)
    if not db_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CitizenNote with ID '{note_id}' not found"
        )

    old_status = db_note.status
    update_data = note_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_note, key, value)
    new_status = db_note.status

    if _sv(old_status) != _sv(new_status):
        _validate_and_record_transition(session, note_id, old_status, new_status, None)

    session.add(db_note)
    session.commit()
    session.refresh(db_note)
    return db_note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_citizen_note(
    note_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE)),
):
    """Archivar una nota ciudadana (soft delete: status=archived)."""
    db_note = session.get(CitizenNote, note_id)
    if not db_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CitizenNote with ID '{note_id}' not found"
        )
    old_status = str(db_note.status)
    db_note.status = "archived"
    _record_status_history(session, note_id, "archived")
    session.add(db_note)
    session.commit()
    return None


@router.get("/{note_id}/history", response_model=List[CitizenNoteStatusHistoryRead])
def read_note_history(
    note_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_staff),
):
    note = session.get(CitizenNote, note_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    entries = session.exec(
        select(CitizenNoteStatusHistory)
        .where(CitizenNoteStatusHistory.note_id == note_id)
        .order_by(CitizenNoteStatusHistory.changed_at.asc())
    ).all()
    return entries
