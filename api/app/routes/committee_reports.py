from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
from datetime import date, datetime
import uuid

from app.db import get_session
from app.models.committee_report import CommitteeReport, CommitteeReportCreate, CommitteeReportRead
from app.models.organization import Organization
from app.models.motion import Motion
from app.models.person import Person
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User
from app.services.legislative_rules import compute_report_deadline

router = APIRouter(prefix="/committee-reports", tags=["Committee Reports"])


@router.get("/", response_model=List[CommitteeReportRead])
def read_committee_reports(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    motion_id: Optional[str] = None,
    organization_id: Optional[str] = None,
    classification: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(CommitteeReport)
    if motion_id:
        statement = statement.where(CommitteeReport.motion_id == motion_id)
    if organization_id:
        statement = statement.where(CommitteeReport.organization_id == organization_id)
    if classification:
        statement = statement.where(CommitteeReport.classification == classification)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/{report_id}", response_model=CommitteeReportRead)
def read_committee_report(
    report_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    report = session.get(CommitteeReport, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CommitteeReport with ID '{report_id}' not found"
        )
    return report


@router.post("/", response_model=CommitteeReportRead, status_code=status.HTTP_201_CREATED)
def create_committee_report(
    report: CommitteeReportCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    org = session.get(Organization, report.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{report.organization_id}' does not exist"
        )
    motion = session.get(Motion, report.motion_id)
    if not motion:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Motion with ID '{report.motion_id}' does not exist"
        )
    if report.rapporteur_id:
        rapporteur = session.get(Person, report.rapporteur_id)
        if not rapporteur:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person with ID '{report.rapporteur_id}' does not exist"
            )

    db_report = CommitteeReport.model_validate(report)
    if not db_report.id:
        db_report.id = f"cr-{uuid.uuid4().hex[:12]}"

    if not db_report.deadline_date:
        notif_date = db_report.notification_date or date.today().isoformat()
        db_report.deadline_date = compute_report_deadline(
            date.fromisoformat(notif_date),
            extended=db_report.extension_granted
        ).isoformat()

    session.add(db_report)
    session.commit()
    session.refresh(db_report)
    return db_report


@router.put("/{report_id}", response_model=CommitteeReportRead)
def update_committee_report(
    report_id: str,
    report_data: CommitteeReportCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_report = session.get(CommitteeReport, report_id)
    if not db_report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CommitteeReport with ID '{report_id}' not found"
        )

    update_data = report_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_report, key, value)

    if not db_report.deadline_date or 'notification_date' in update_data or 'extension_granted' in update_data:
        notif_date = db_report.notification_date or date.today().isoformat()
        db_report.deadline_date = compute_report_deadline(
            date.fromisoformat(notif_date),
            extended=db_report.extension_granted
        ).isoformat()

    session.add(db_report)
    session.commit()
    session.refresh(db_report)
    return db_report


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_committee_report(
    report_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_report = session.get(CommitteeReport, report_id)
    if not db_report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CommitteeReport with ID '{report_id}' not found"
        )
    session.delete(db_report)
    session.commit()
    return None
