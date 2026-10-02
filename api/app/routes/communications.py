from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid
from datetime import datetime

from app.db import get_session
from app.models.official_communication import (
    OfficialCommunication, OfficialCommunicationCreate,
    OfficialCommunicationRead, OfficialCommunicationPatch,
)
from app.models.citizen_note import CitizenNote
from app.models.motion import Motion
from app.models.enums import CommunicationType, CommunicationStatus, CitizenNoteStatus
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/communications", tags=["Official Communications"])


def _next_identifier(session: Session, year: int | None = None) -> str:
    if year is None:
        year = datetime.utcnow().year
    existing = session.exec(
        select(OfficialCommunication).where(
            OfficialCommunication.identifier.like(f"COM-{year}-%")  # type: ignore[arg-type]
        )
    ).all()
    max_num = 0
    for com in existing:
        if com.identifier:
            parts = com.identifier.rsplit("-", 1)
            if len(parts) == 2:
                try:
                    num = int(parts[1])
                    if num > max_num:
                        max_num = num
                except ValueError:
                    pass
    return f"COM-{year}-{max_num + 1:04d}"


@router.get("/", response_model=List[OfficialCommunicationRead])
def list_communications(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    status: Optional[str] = None,
    comm_type: Optional[str] = None,
    motion_id: Optional[str] = None,
    citizen_note_id: Optional[str] = None,
    session: Session = Depends(get_session),
    _current_user: User | None = Depends(get_current_user_optional),
):
    stmt = select(OfficialCommunication)
    if status:
        stmt = stmt.where(OfficialCommunication.status == status)
    if comm_type:
        stmt = stmt.where(OfficialCommunication.comm_type == comm_type)
    if motion_id:
        stmt = stmt.where(OfficialCommunication.motion_id == motion_id)
    if citizen_note_id:
        stmt = stmt.where(OfficialCommunication.citizen_note_id == citizen_note_id)
    stmt = stmt.offset(offset).limit(limit).order_by(OfficialCommunication.created_at.desc())  # type: ignore[attr-defined]
    return session.exec(stmt).all()


@router.get("/{comm_id}", response_model=OfficialCommunicationRead)
def read_communication(
    comm_id: str,
    session: Session = Depends(get_session),
    _current_user: User | None = Depends(get_current_user_optional),
):
    com = session.get(OfficialCommunication, comm_id)
    if not com:
        raise HTTPException(status_code=404, detail="Communication not found")
    return com


@router.post("/", response_model=OfficialCommunicationRead, status_code=status.HTTP_201_CREATED)
def create_communication(
    comm: OfficialCommunicationCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE)),
):
    db_com = OfficialCommunication.model_validate(comm)
    if not db_com.id:
        db_com.id = f"com-{uuid.uuid4().hex[:12]}"
    if not db_com.identifier:
        db_com.identifier = _next_identifier(session)
    session.add(db_com)
    session.commit()
    session.refresh(db_com)
    return db_com


@router.put("/{comm_id}", response_model=OfficialCommunicationRead)
def update_communication(
    comm_id: str,
    comm_data: OfficialCommunicationCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
):
    db_com = session.get(OfficialCommunication, comm_id)
    if not db_com:
        raise HTTPException(status_code=404, detail="Communication not found")
    update_data = comm_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_com, key, value)
    session.add(db_com)
    session.commit()
    session.refresh(db_com)
    return db_com


@router.delete("/{comm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_communication(
    comm_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE)),
):
    db_com = session.get(OfficialCommunication, comm_id)
    if not db_com:
        raise HTTPException(status_code=404, detail="Communication not found")
    session.delete(db_com)
    session.commit()
    return None


@router.post("/{comm_id}/mark-sent", response_model=OfficialCommunicationRead)
def mark_sent(
    comm_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
    current_user: User = Depends(get_current_user_optional),
):
    db_com = session.get(OfficialCommunication, comm_id)
    if not db_com:
        raise HTTPException(status_code=404, detail="Communication not found")
    db_com.status = CommunicationStatus.SENT
    db_com.sent_at = datetime.utcnow().isoformat()
    db_com.issued_by_id = current_user.id if current_user else db_com.issued_by_id
    session.add(db_com)
    session.commit()
    session.refresh(db_com)
    return db_com


@router.post("/{comm_id}/acknowledge", response_model=OfficialCommunicationRead)
def acknowledge(
    comm_id: str,
    received_by_name: str = Query(default="", max_length=200),
    receipt_reference: str = Query(default="", max_length=200),
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
):
    db_com = session.get(OfficialCommunication, comm_id)
    if not db_com:
        raise HTTPException(status_code=404, detail="Communication not found")
    db_com.status = CommunicationStatus.RECEIVED
    db_com.received_at = datetime.utcnow().isoformat()
    db_com.received_by_name = received_by_name or None
    db_com.receipt_reference = receipt_reference or None
    session.add(db_com)

    if db_com.citizen_note_id:
        note = session.get(CitizenNote, db_com.citizen_note_id)
        if note and note.status == CitizenNoteStatus.DERIVED_TO_DEM:
            note.status = CitizenNoteStatus.COMPLETED
            session.add(note)

    session.commit()
    session.refresh(db_com)
    return db_com


@router.post("/from-motion/{motion_id}", response_model=OfficialCommunicationRead, status_code=status.HTTP_201_CREATED)
def create_from_motion(
    motion_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE)),
    current_user: User = Depends(get_current_user_optional),
):
    motion = session.get(Motion, motion_id)
    if not motion:
        raise HTTPException(status_code=404, detail="Motion not found")
    content = f"Transmision de {motion.identifier or 'mocion'}: {motion.text[:200]}"
    db_com = OfficialCommunication(
        id=f"com-{uuid.uuid4().hex[:12]}",
        identifier=_next_identifier(session),
        comm_type=CommunicationType.ORDINANCE_TRANSMISSION,
        motion_id=motion_id,
        content=content,
        status=CommunicationStatus.DRAFT,
        issued_by_id=current_user.id if current_user else None,
    )
    session.add(db_com)
    session.commit()
    session.refresh(db_com)
    return db_com


@router.post("/from-note/{note_id}", response_model=OfficialCommunicationRead, status_code=status.HTTP_201_CREATED)
def create_from_note(
    note_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE)),
    current_user: User = Depends(get_current_user_optional),
):
    note = session.get(CitizenNote, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Citizen note not found")
    content = f"Derivacion de nota {note.tracking_number}: {note.text[:200]}"
    db_com = OfficialCommunication(
        id=f"com-{uuid.uuid4().hex[:12]}",
        identifier=_next_identifier(session),
        comm_type=CommunicationType.NOTE_DERIVATION,
        citizen_note_id=note_id,
        content=content,
        status=CommunicationStatus.DRAFT,
        issued_by_id=current_user.id if current_user else None,
    )
    session.add(db_com)
    session.commit()
    session.refresh(db_com)
    return db_com
