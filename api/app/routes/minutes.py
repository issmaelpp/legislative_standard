from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.minutes import Minutes, MinutesCreate, MinutesRead, MinutesPatch
from app.models.minutes_version import MinutesVersion, MinutesVersionRead
from app.models.event import Event
from app.models.person import Person
from app.dependencies.auth import require_permission, get_current_user, get_current_user_optional
from app.models.user import Permission, User
from app.models.enums import MinutesApprovalStatus, SignatureStatus
from app.services.integrity import sha256_hex

router = APIRouter(prefix="/minutes", tags=["Minutes"])


def _snapshot_version(session: Session, minutes: Minutes, user: User | None):
    version = MinutesVersion(
        id=f"minver-{uuid.uuid4().hex[:12]}",
        minutes_id=minutes.id,
        text=minutes.text,
        approval_status_snapshot=minutes.approval_status,
        edited_by_id=user.id if user else None,
    )
    session.add(version)


def _invalidate_signature(minutes: Minutes):
    minutes.signature_status = SignatureStatus.UNSIGNED
    minutes.content_hash = None
    minutes.signed_by_id = None
    minutes.signed_at = None
    minutes.countersigned_by_id = None
    minutes.countersigned_at = None


@router.get("/", response_model=List[MinutesRead])
def read_minutes(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    event_id: Optional[str] = None,
    approval_status: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Minutes)
    if event_id:
        statement = statement.where(Minutes.event_id == event_id)
    if approval_status:
        statement = statement.where(Minutes.approval_status == approval_status)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/{minutes_id}", response_model=MinutesRead)
def read_minute(
    minutes_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    minute = session.get(Minutes, minutes_id)
    if not minute:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Minutes with ID '{minutes_id}' not found"
        )
    return minute


@router.post("/", response_model=MinutesRead, status_code=status.HTTP_201_CREATED)
def create_minutes(
    minutes: MinutesCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    event = session.get(Event, minutes.event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event with ID '{minutes.event_id}' does not exist"
        )
    if minutes.recorded_by_id:
        person = session.get(Person, minutes.recorded_by_id)
        if not person:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person with ID '{minutes.recorded_by_id}' does not exist"
            )

    db_minutes = Minutes.model_validate(minutes)
    if not db_minutes.id:
        db_minutes.id = f"min-{uuid.uuid4().hex[:12]}"

    session.add(db_minutes)
    session.commit()
    session.refresh(db_minutes)
    return db_minutes


@router.put("/{minutes_id}", response_model=MinutesRead)
def update_minutes(
    minutes_id: str,
    minutes_data: MinutesCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
    current_user: User = Depends(get_current_user),
):
    db_minutes = session.get(Minutes, minutes_id)
    if not db_minutes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Minutes with ID '{minutes_id}' not found"
        )

    text_changed = db_minutes.text != minutes_data.text
    status_changed = db_minutes.approval_status != minutes_data.approval_status

    if text_changed or status_changed:
        _snapshot_version(session, db_minutes, current_user)

    update_data = minutes_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_minutes, key, value)

    if text_changed and db_minutes.signature_status != SignatureStatus.UNSIGNED:
        _invalidate_signature(db_minutes)

    session.add(db_minutes)
    session.commit()
    session.refresh(db_minutes)
    return db_minutes


@router.patch("/{minutes_id}", response_model=MinutesRead)
def patch_minutes(
    minutes_id: str,
    minutes_data: MinutesPatch,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
    current_user: User = Depends(get_current_user),
):
    db_minutes = session.get(Minutes, minutes_id)
    if not db_minutes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Minutes with ID '{minutes_id}' not found"
        )

    update_data = minutes_data.model_dump(exclude_unset=True)

    text_changed = "text" in update_data and update_data["text"] != db_minutes.text
    status_changing = "approval_status" in update_data

    if text_changed or status_changing:
        _snapshot_version(session, db_minutes, current_user)

    for key, value in update_data.items():
        setattr(db_minutes, key, value)

    if text_changed and db_minutes.signature_status != SignatureStatus.UNSIGNED:
        _invalidate_signature(db_minutes)

    if "approval_status" in update_data and update_data["approval_status"] in (
        MinutesApprovalStatus.APPROVED,
        MinutesApprovalStatus.APPROVED_WITH_CORRECTIONS,
    ):
        if db_minutes.text:
            db_minutes.content_hash = sha256_hex(db_minutes.text)

    session.add(db_minutes)
    session.commit()
    session.refresh(db_minutes)
    return db_minutes


@router.delete("/{minutes_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_minutes(
    minutes_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_minutes = session.get(Minutes, minutes_id)
    if not db_minutes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Minutes with ID '{minutes_id}' not found"
        )
    session.delete(db_minutes)
    session.commit()
    return None


@router.post("/{minutes_id}/sign", response_model=MinutesRead)
def sign_minutes(
    minutes_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
    current_user: User = Depends(get_current_user),
):
    db_minutes = session.get(Minutes, minutes_id)
    if not db_minutes:
        raise HTTPException(status_code=404, detail="Minutes not found")
    if db_minutes.approval_status == MinutesApprovalStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot sign minutes that are still pending approval")
    if not db_minutes.content_hash:
        raise HTTPException(status_code=400, detail="Minutes must have a content hash (approve first)")

    db_minutes.signature_status = SignatureStatus.SIGNED
    db_minutes.signed_by_id = current_user.id
    db_minutes.signed_at = datetime.utcnow().isoformat()

    session.add(db_minutes)
    session.commit()
    session.refresh(db_minutes)
    return db_minutes


@router.post("/{minutes_id}/countersign", response_model=MinutesRead)
def countersign_minutes(
    minutes_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
    current_user: User = Depends(get_current_user),
):
    db_minutes = session.get(Minutes, minutes_id)
    if not db_minutes:
        raise HTTPException(status_code=404, detail="Minutes not found")
    if db_minutes.signature_status != SignatureStatus.SIGNED:
        raise HTTPException(status_code=400, detail="Minutes must be signed before countersigning")

    db_minutes.signature_status = SignatureStatus.COUNTERSIGNED
    db_minutes.countersigned_by_id = current_user.id
    db_minutes.countersigned_at = datetime.utcnow().isoformat()

    session.add(db_minutes)
    session.commit()
    session.refresh(db_minutes)
    return db_minutes


@router.get("/{minutes_id}/versions", response_model=List[MinutesVersionRead])
def list_versions(
    minutes_id: str,
    session: Session = Depends(get_session),
    _current_user: User | None = Depends(get_current_user_optional),
):
    minute = session.get(Minutes, minutes_id)
    if not minute:
        raise HTTPException(status_code=404, detail="Minutes not found")

    versions = session.exec(
        select(MinutesVersion)
        .where(MinutesVersion.minutes_id == minutes_id)
        .order_by(MinutesVersion.created_at.desc())  # type: ignore[attr-defined]
    ).all()
    return versions
