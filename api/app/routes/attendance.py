from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.attendance import AttendanceRecord, AttendanceRecordCreate, AttendanceRecordRead
from app.models.event import Event
from app.models.person import Person
from app.dependencies.auth import require_permission, require_staff, get_current_user_optional
from app.models.user import Permission, User
from app.services.attendance_analysis import update_quorum, notable_absences

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.get("/", response_model=List[AttendanceRecordRead])
def read_attendance(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    event_id: Optional[str] = None,
    person_id: Optional[str] = None,
    status: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(AttendanceRecord)
    if event_id:
        statement = statement.where(AttendanceRecord.event_id == event_id)
    if person_id:
        statement = statement.where(AttendanceRecord.person_id == person_id)
    if status:
        statement = statement.where(AttendanceRecord.status == status)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/notable-absences")
def get_notable_absences(
    organization_id: str = Query(...),
    session: Session = Depends(get_session),
    _user = Depends(require_staff),
):
    """Art. 9: inasistencia notable — 3 ausencias consecutivas o 5 alternadas injustificadas."""
    return notable_absences(session, organization_id)


@router.get("/{attendance_id}", response_model=AttendanceRecordRead)
def read_attendance_record(
    attendance_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    record = session.get(AttendanceRecord, attendance_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AttendanceRecord with ID '{attendance_id}' not found"
        )
    return record


@router.post("/", response_model=AttendanceRecordRead, status_code=status.HTTP_201_CREATED)
def create_attendance_record(
    attendance: AttendanceRecordCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    event = session.get(Event, attendance.event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event with ID '{attendance.event_id}' does not exist"
        )
    person = session.get(Person, attendance.person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Person with ID '{attendance.person_id}' does not exist"
        )

    db_record = AttendanceRecord.model_validate(attendance)
    if not db_record.id:
        db_record.id = f"ar-{uuid.uuid4().hex[:12]}"

    session.add(db_record)
    session.commit()
    session.refresh(db_record)
    update_quorum(session, attendance.event_id)
    return db_record


@router.put("/{attendance_id}", response_model=AttendanceRecordRead)
def update_attendance_record(
    attendance_id: str,
    attendance_data: AttendanceRecordCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_record = session.get(AttendanceRecord, attendance_id)
    if not db_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AttendanceRecord with ID '{attendance_id}' not found"
        )

    update_data = attendance_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_record, key, value)

    session.add(db_record)
    session.commit()
    session.refresh(db_record)
    update_quorum(session, db_record.event_id)
    return db_record


@router.delete("/{attendance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attendance_record(
    attendance_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_record = session.get(AttendanceRecord, attendance_id)
    if not db_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"AttendanceRecord with ID '{attendance_id}' not found"
        )
    session.delete(db_record)
    session.commit()
    update_quorum(session, db_record.event_id)
    return None
