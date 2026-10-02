from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
from datetime import date
import uuid

from app.db import get_session
from app.models.legislative_stage import LegislativeStage, LegislativeStageCreate, LegislativeStageRead
from app.models.motion import Motion
from app.models.vote_event import VoteEvent
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User
from app.models.enums import LegislativeStageEnum, MotionRequirement

router = APIRouter(prefix="/legislative-stages", tags=["Legislative Stages"])


@router.get("/", response_model=List[LegislativeStageRead])
def read_legislative_stages(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    motion_id: Optional[str] = None,
    stage: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(LegislativeStage)
    if motion_id:
        statement = statement.where(LegislativeStage.motion_id == motion_id)
    if stage:
        statement = statement.where(LegislativeStage.stage == stage)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/{legislative_stage_id}", response_model=LegislativeStageRead)
def read_legislative_stage(
    legislative_stage_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    ls = session.get(LegislativeStage, legislative_stage_id)
    if not ls:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LegislativeStage with ID '{legislative_stage_id}' not found"
        )
    return ls


@router.post("/", response_model=LegislativeStageRead, status_code=status.HTTP_201_CREATED)
def create_legislative_stage(
    legislative_stage: LegislativeStageCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    motion = session.get(Motion, legislative_stage.motion_id)
    if not motion:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Motion with ID '{legislative_stage.motion_id}' does not exist"
        )

    raw_stage = legislative_stage.stage
    stage_val = raw_stage.value if hasattr(raw_stage, 'value') else str(raw_stage)
    motion_req = motion.requirement
    motion_req_val = motion_req.value if hasattr(motion_req, 'value') else str(motion_req) if motion_req else None

    if stage_val == "second_reading" and motion_req_val == "double_reading":
        from app.services.legislative_rules import validate_double_reading
        stage_date_str = legislative_stage.date or date.today().isoformat()
        validate_double_reading(session, legislative_stage.motion_id, date.fromisoformat(stage_date_str))

    if legislative_stage.vote_event_id:
        ve = session.get(VoteEvent, legislative_stage.vote_event_id)
        if not ve:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"VoteEvent with ID '{legislative_stage.vote_event_id}' does not exist"
            )

    db_ls = LegislativeStage.model_validate(legislative_stage)
    if not db_ls.id:
        db_ls.id = f"ls-{uuid.uuid4().hex[:12]}"

    session.add(db_ls)
    session.commit()
    session.refresh(db_ls)
    return db_ls


@router.put("/{legislative_stage_id}", response_model=LegislativeStageRead)
def update_legislative_stage(
    legislative_stage_id: str,
    legislative_stage_data: LegislativeStageCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_ls = session.get(LegislativeStage, legislative_stage_id)
    if not db_ls:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LegislativeStage with ID '{legislative_stage_id}' not found"
        )

    update_data = legislative_stage_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_ls, key, value)

    session.add(db_ls)
    session.commit()
    session.refresh(db_ls)
    return db_ls


@router.delete("/{legislative_stage_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_legislative_stage(
    legislative_stage_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_ls = session.get(LegislativeStage, legislative_stage_id)
    if not db_ls:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LegislativeStage with ID '{legislative_stage_id}' not found"
        )
    session.delete(db_ls)
    session.commit()
    return None
