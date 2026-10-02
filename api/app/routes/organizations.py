from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.organization import Organization, OrganizationCreate, OrganizationRead
from app.models.area import Area
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/organizations", tags=["Organizations"])

@router.get("/", response_model=List[OrganizationRead])
def read_organizations(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    name: Optional[str] = None,
    classification: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Organization)
    if name:
        statement = statement.where(Organization.name.contains(name))
    if classification:
        statement = statement.where(Organization.classification == classification)
    statement = statement.offset(offset).limit(limit)
    orgs = session.exec(statement).all()
    return orgs

@router.get("/{org_id}", response_model=OrganizationRead)
def read_organization(org_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    org = session.get(Organization, org_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with ID '{org_id}' not found"
        )
    return org

@router.get("/by-slug/{slug}", response_model=OrganizationRead)
def read_organization_by_slug(slug: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    org = session.exec(select(Organization).where(Organization.slug == slug)).first()
    if not org:
        org = session.get(Organization, slug)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with slug '{slug}' not found"
        )
    return org

@router.post("/", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
def create_organization(
    org: OrganizationCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    db_org = Organization.model_validate(org)
    
    if not db_org.id:
        db_org.id = f"org-{uuid.uuid4().hex[:12]}"
        
    existing = session.get(Organization, db_org.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{db_org.id}' already exists"
        )
        
    # Validate relationships
    if db_org.parent_id:
        parent = session.get(Organization, db_org.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent organization with ID '{db_org.parent_id}' does not exist"
            )
            
    if db_org.area_id:
        area = session.get(Area, db_org.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{db_org.area_id}' does not exist"
            )
            
    session.add(db_org)
    session.commit()
    session.refresh(db_org)
    return db_org

@router.put("/{org_id}", response_model=OrganizationRead)
def update_organization(
    org_id: str,
    org_data: OrganizationCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_org = session.get(Organization, org_id)
    if not db_org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with ID '{org_id}' not found"
        )
        
    # Validate relationships
    if org_data.parent_id:
        if org_data.parent_id == org_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An organization cannot be its own parent"
            )
        parent = session.get(Organization, org_data.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent organization with ID '{org_data.parent_id}' does not exist"
            )
            
    if org_data.area_id:
        area = session.get(Area, org_data.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{org_data.area_id}' does not exist"
            )
            
    update_data = org_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_org, key, value)
        
    session.add(db_org)
    session.commit()
    session.refresh(db_org)
    return db_org

@router.delete("/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_organization(
    org_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_org = session.get(Organization, org_id)
    if not db_org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Organization with ID '{org_id}' not found"
        )
    session.delete(db_org)
    session.commit()
    return None
