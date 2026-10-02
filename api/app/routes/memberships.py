from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.membership import Membership, MembershipCreate, MembershipRead
from app.models.person import Person
from app.models.organization import Organization
from app.models.post import Post
from app.models.area import Area
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/memberships", tags=["Memberships"])

@router.get("/", response_model=List[MembershipRead])
def read_memberships(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    person_id: Optional[str] = None,
    organization_id: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Membership)
    if person_id:
        statement = statement.where(Membership.person_id == person_id)
    if organization_id:
        statement = statement.where(Membership.organization_id == organization_id)
    statement = statement.offset(offset).limit(limit)
    memberships = session.exec(statement).all()
    return memberships

@router.get("/{membership_id}", response_model=MembershipRead)
def read_membership(membership_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    membership = session.get(Membership, membership_id)
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Membership with ID '{membership_id}' not found"
        )
    return membership

@router.post("/", response_model=MembershipRead, status_code=status.HTTP_201_CREATED)
def create_membership(
    membership: MembershipCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    db_membership = Membership.model_validate(membership)
    
    if not db_membership.id:
        db_membership.id = f"membership-{uuid.uuid4().hex[:12]}"
        
    existing = session.get(Membership, db_membership.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Membership with ID '{db_membership.id}' already exists"
        )
        
    # Validate relationships
    person = session.get(Person, db_membership.person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Person with ID '{db_membership.person_id}' does not exist"
        )
        
    org = session.get(Organization, db_membership.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{db_membership.organization_id}' does not exist"
        )
        
    if db_membership.post_id:
        post = session.get(Post, db_membership.post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Post with ID '{db_membership.post_id}' does not exist"
            )
            
    if db_membership.on_behalf_of_id:
        obo = session.get(Organization, db_membership.on_behalf_of_id)
        if not obo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"On behalf of Organization with ID '{db_membership.on_behalf_of_id}' does not exist"
            )
            
    if db_membership.area_id:
        area = session.get(Area, db_membership.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{db_membership.area_id}' does not exist"
            )
            
    session.add(db_membership)
    session.commit()
    session.refresh(db_membership)
    return db_membership

@router.put("/{membership_id}", response_model=MembershipRead)
def update_membership(
    membership_id: str,
    membership_data: MembershipCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_membership = session.get(Membership, membership_id)
    if not db_membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Membership with ID '{membership_id}' not found"
        )
        
    # Validate relationships
    person = session.get(Person, membership_data.person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Person with ID '{membership_data.person_id}' does not exist"
        )
        
    org = session.get(Organization, membership_data.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{membership_data.organization_id}' does not exist"
        )
        
    if membership_data.post_id:
        post = session.get(Post, membership_data.post_id)
        if not post:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Post with ID '{membership_data.post_id}' does not exist"
            )
            
    if membership_data.on_behalf_of_id:
        obo = session.get(Organization, membership_data.on_behalf_of_id)
        if not obo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"On behalf of Organization with ID '{membership_data.on_behalf_of_id}' does not exist"
            )
            
    if membership_data.area_id:
        area = session.get(Area, membership_data.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{membership_data.area_id}' does not exist"
            )
            
    update_data = membership_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_membership, key, value)
        
    session.add(db_membership)
    session.commit()
    session.refresh(db_membership)
    return db_membership

@router.delete("/{membership_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_membership(
    membership_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_membership = session.get(Membership, membership_id)
    if not db_membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Membership with ID '{membership_id}' not found"
        )
    session.delete(db_membership)
    session.commit()
    return None
