from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.area import Area, AreaCreate, AreaRead
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/areas", tags=["Areas"])

@router.get("/", response_model=List[AreaRead])
def read_areas(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    name: Optional[str] = None,
    classification: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Area)
    if name:
        statement = statement.where(Area.name.contains(name))
    if classification:
        statement = statement.where(Area.classification == classification)
    statement = statement.offset(offset).limit(limit)
    areas = session.exec(statement).all()
    return areas

@router.get("/{area_id}", response_model=AreaRead)
def read_area(area_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    area = session.get(Area, area_id)
    if not area:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Area with ID '{area_id}' not found"
        )
    return area

@router.post("/", response_model=AreaRead, status_code=status.HTTP_201_CREATED)
def create_area(
    area: AreaCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    db_area = Area.model_validate(area)
    
    if not db_area.id:
        db_area.id = f"area-{uuid.uuid4().hex[:12]}"
        
    existing = session.get(Area, db_area.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Area with ID '{db_area.id}' already exists"
        )
        
    if db_area.parent_id:
        parent = session.get(Area, db_area.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent area with ID '{db_area.parent_id}' does not exist"
            )
            
    session.add(db_area)
    session.commit()
    session.refresh(db_area)
    return db_area

@router.put("/{area_id}", response_model=AreaRead)
def update_area(
    area_id: str,
    area_data: AreaCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_area = session.get(Area, area_id)
    if not db_area:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Area with ID '{area_id}' not found"
        )
        
    if area_data.parent_id:
        if area_data.parent_id == area_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An area cannot be its own parent"
            )
        parent = session.get(Area, area_data.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent area with ID '{area_data.parent_id}' does not exist"
            )
            
    update_data = area_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_area, key, value)
        
    session.add(db_area)
    session.commit()
    session.refresh(db_area)
    return db_area

@router.delete("/{area_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_area(
    area_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_area = session.get(Area, area_id)
    if not db_area:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Area with ID '{area_id}' not found"
        )
    session.delete(db_area)
    session.commit()
    return None
