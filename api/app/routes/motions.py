from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.motion import Motion, MotionCreate, MotionRead, MotionPatch
from app.models.organization import Organization
from app.models.person import Person
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/motions", tags=["Motions"])


@router.get("/", response_model=List[MotionRead])
def read_motions(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    organization_id: Optional[str] = None,
    classification: Optional[str] = None,
    result: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    """Listar mociones con filtros opcionales."""
    statement = select(Motion)
    if organization_id:
        statement = statement.where(Motion.organization_id == organization_id)
    if classification:
        statement = statement.where(Motion.classification == classification)
    if result:
        statement = statement.where(Motion.result == result)
    statement = statement.offset(offset).limit(limit)
    motions = session.exec(statement).all()
    return motions


@router.get("/{motion_id}", response_model=MotionRead)
def read_motion(motion_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    """Obtener una moción por ID."""
    motion = session.get(Motion, motion_id)
    if not motion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Motion with ID '{motion_id}' not found"
        )
    return motion


@router.get("/by-slug/{slug}", response_model=MotionRead)
def read_motion_by_slug(slug: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    """Obtener una moción por slug."""
    motion = session.exec(select(Motion).where(Motion.slug == slug)).first()
    if not motion:
        motion = session.get(Motion, slug)
    if not motion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Motion with slug '{slug}' not found"
        )
    return motion


@router.post("/", response_model=MotionRead, status_code=status.HTTP_201_CREATED)
def create_motion(
    motion: MotionCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    """Crear una nueva moción."""
    # Validar organización
    org = session.get(Organization, motion.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{motion.organization_id}' does not exist"
        )
    
    # Validar creador si se proporciona
    if motion.creator_id:
        creator = session.get(Person, motion.creator_id)
        if not creator:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person (creator) with ID '{motion.creator_id}' does not exist"
            )
    
    db_motion = Motion.model_validate(motion)
    if not db_motion.id:
        db_motion.id = f"motion-{uuid.uuid4().hex[:12]}"
    
    session.add(db_motion)
    session.commit()
    session.refresh(db_motion)
    return db_motion


@router.put("/{motion_id}", response_model=MotionRead)
def update_motion(
    motion_id: str,
    motion_data: MotionCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    """Actualizar una moción completamente."""
    db_motion = session.get(Motion, motion_id)
    if not db_motion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Motion with ID '{motion_id}' not found"
        )
    
    # Validar organización si cambia
    if motion_data.organization_id != db_motion.organization_id:
        org = session.get(Organization, motion_data.organization_id)
        if not org:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization with ID '{motion_data.organization_id}' does not exist"
            )
    
    update_data = motion_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_motion, key, value)
    
    session.add(db_motion)
    session.commit()
    session.refresh(db_motion)
    return db_motion


@router.patch("/{motion_id}", response_model=MotionRead)
def patch_motion(
    motion_id: str,
    motion_data: MotionPatch,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    """Actualizar parcialmente una mocion."""
    db_motion = session.get(Motion, motion_id)
    if not db_motion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Motion with ID '{motion_id}' not found"
        )

    update_data = motion_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_motion, key, value)
    
    session.add(db_motion)
    session.commit()
    session.refresh(db_motion)
    return db_motion


@router.delete("/{motion_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_motion(
    motion_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    """Eliminar una moción."""
    db_motion = session.get(Motion, motion_id)
    if not db_motion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Motion with ID '{motion_id}' not found"
        )
    session.delete(db_motion)
    session.commit()
    return None
