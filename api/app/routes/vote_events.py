from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.vote_event import VoteEvent, VoteEventCreate, VoteEventRead, MotionResult
from app.models.vote import Vote, VoteCreate, VoteRead
from app.models.motion import Motion
from app.models.organization import Organization
from app.models.person import Person
from app.dependencies.auth import require_permission, require_staff, get_current_user_optional
from app.models.user import Permission, User
from app.services.scrutiny import recompute_counts, derive_result, get_total_members

router = APIRouter(prefix="/vote-events", tags=["Vote Events"])


# ==================== VOTE EVENTS ====================

@router.get("/", response_model=List[VoteEventRead])
def read_vote_events(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    motion_id: Optional[str] = None,
    organization_id: Optional[str] = None,
    legislative_session_id: Optional[str] = None,
    result: Optional[str] = None,
    response: Response = Response(),
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    """Listar eventos de votación con filtros opcionales."""
    statement = select(VoteEvent)
    if motion_id:
        statement = statement.where(VoteEvent.motion_id == motion_id)
    if organization_id:
        statement = statement.where(VoteEvent.organization_id == organization_id)
    if legislative_session_id:
        statement = statement.where(VoteEvent.legislative_session_id == legislative_session_id)
    if result:
        statement = statement.where(VoteEvent.result == result)
    statement = statement.offset(offset).limit(limit)
    vote_events = session.exec(statement).all()
    return vote_events


@router.get("/{vote_event_id}", response_model=VoteEventRead)
def read_vote_event(vote_event_id: str, response: Response = Response(), session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    """Obtener un evento de votación por ID."""
    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )
    return vote_event


@router.post("/", response_model=VoteEventRead, status_code=status.HTTP_201_CREATED)
def create_vote_event(
    vote_event: VoteEventCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    """Crear un nuevo evento de votación."""
    # Validar moción si se proporciona
    if vote_event.motion_id:
        motion = session.get(Motion, vote_event.motion_id)
        if not motion:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Motion with ID '{vote_event.motion_id}' does not exist"
            )
    
    # Validar organización si se proporciona
    if vote_event.organization_id:
        org = session.get(Organization, vote_event.organization_id)
        if not org:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with ID '{vote_event.organization_id}' does not exist"
            )
    
    db_vote_event = VoteEvent.model_validate(vote_event)
    if not db_vote_event.id:
        db_vote_event.id = f"vote-event-{uuid.uuid4().hex[:12]}"
    
    session.add(db_vote_event)
    session.commit()
    session.refresh(db_vote_event)
    return db_vote_event


@router.put("/{vote_event_id}", response_model=VoteEventRead)
def update_vote_event(
    vote_event_id: str,
    vote_event_data: VoteEventCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    """Actualizar un evento de votación completamente."""
    db_vote_event = session.get(VoteEvent, vote_event_id)
    if not db_vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )
    
    update_data = vote_event_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_vote_event, key, value)
    
    session.add(db_vote_event)
    session.commit()
    session.refresh(db_vote_event)
    return db_vote_event


@router.delete("/{vote_event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vote_event(
    vote_event_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    """Eliminar un evento de votación."""
    db_vote_event = session.get(VoteEvent, vote_event_id)
    if not db_vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )
    session.delete(db_vote_event)
    session.commit()
    return None


# ==================== VOTES (Individual votes within a vote event) ====================

@router.get("/{vote_event_id}/votes/", response_model=List[VoteRead])
def read_votes_for_vote_event(
    vote_event_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    """Listar todos los votos individuales de un evento de votación."""
    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )
    
    statement = select(Vote).where(Vote.vote_event_id == vote_event_id)
    votes = session.exec(statement).all()
    return votes


@router.post("/{vote_event_id}/votes/", response_model=VoteRead, status_code=status.HTTP_201_CREATED)
def create_vote(
    vote_event_id: str,
    vote: VoteCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    """Registrar un voto individual en un evento de votación."""
    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )
    
    # Validar votante si se proporciona
    if vote.voter_id:
        voter = session.get(Person, vote.voter_id)
        if not voter:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person (voter) with ID '{vote.voter_id}' does not exist"
            )
    
    # Crear el voto con el vote_event_id de la URL
    vote_data = vote.model_dump()
    vote_data["vote_event_id"] = vote_event_id
    
    db_vote = Vote(**vote_data)
    if not db_vote.id:
        db_vote.id = f"vote-{uuid.uuid4().hex[:12]}"
    
    session.add(db_vote)
    session.commit()
    session.refresh(db_vote)
    recompute_counts(session, vote_event_id)
    return db_vote


from pydantic import BaseModel


class TieBreakRequest(BaseModel):
    option: str


@router.post("/{vote_event_id}/close", response_model=VoteEventRead)
def close_vote_event(
    vote_event_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_staff),
):
    """Cierra el evento de votacion, deriva el resultado y lo persiste."""
    from app.models.enums import MotionRequirement

    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )

    counts = recompute_counts(session, vote_event_id)

    requirement = None
    total_members = 13
    if vote_event.motion_id:
        motion = session.get(Motion, vote_event.motion_id)
        if motion:
            requirement = motion.requirement
        if vote_event.organization_id:
            computed = get_total_members(session, vote_event.organization_id)
            if computed is not None:
                total_members = computed
    elif vote_event.organization_id:
        computed = get_total_members(session, vote_event.organization_id)
        if computed is not None:
            total_members = computed

    result, is_tie = derive_result(counts, requirement, total_members)

    vote_event.result = result.value if result else None
    vote_event.counts = {**counts, "tie": is_tie}
    session.add(vote_event)
    session.commit()
    session.refresh(vote_event)
    return vote_event


@router.post("/{vote_event_id}/president-tiebreak", response_model=VoteEventRead)
def president_tiebreak(
    vote_event_id: str,
    body: TieBreakRequest,
    session: Session = Depends(get_session),
    _user = Depends(require_staff),
):
    """Desempate por el presidente (Art. 100). Registra el desempate y fija el resultado."""
    from app.models.enums import MotionResult

    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"VoteEvent with ID '{vote_event_id}' not found"
        )

    if body.option not in ("yes", "no"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="option must be 'yes' or 'no'"
        )

    counts = vote_event.counts or {}
    if not counts.get("tie", False):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La votación no registra empate"
        )

    result = MotionResult.PASS if body.option == "yes" else MotionResult.FAIL
    vote_event.result = result.value
    vote_event.counts = {**counts, "president_tiebreak": body.option}
    session.add(vote_event)
    session.commit()
    session.refresh(vote_event)
    return vote_event
