from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.person import Person, PersonCreate, PersonRead, PersonPatch
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/people", tags=["People"])

@router.get("/", response_model=List[PersonRead])
def read_people(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    name: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Person)
    if name:
        statement = statement.where(Person.name.contains(name))
    statement = statement.offset(offset).limit(limit)
    people = session.exec(statement).all()
    return people

@router.get("/{person_id}", response_model=PersonRead)
def read_person(person_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    person = session.get(Person, person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Person with ID '{person_id}' not found"
        )
    return person

@router.get("/by-slug/{slug}", response_model=PersonRead)
def read_person_by_slug(slug: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    person = session.exec(select(Person).where(Person.slug == slug)).first()
    if not person:
        person = session.get(Person, slug)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Person with slug '{slug}' not found"
        )
    return person

@router.post("/", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(
    person: PersonCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    db_person = Person.model_validate(person)
    
    if not db_person.id:
        db_person.id = f"person-{uuid.uuid4().hex[:12]}"
    
    existing = session.get(Person, db_person.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Person with ID '{db_person.id}' already exists"
        )
    
    session.add(db_person)
    session.commit()
    session.refresh(db_person)
    return db_person

@router.put("/{person_id}", response_model=PersonRead)
def update_person(
    person_id: str,
    person_data: PersonCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_person = session.get(Person, person_id)
    if not db_person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Person with ID '{person_id}' not found"
        )
    
    update_data = person_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_person, key, value)
        
    session.add(db_person)
    session.commit()
    session.refresh(db_person)
    return db_person

@router.patch("/{person_id}", response_model=PersonRead)
def patch_person(
    person_id: str,
    person_data: PersonPatch,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_person = session.get(Person, person_id)
    if not db_person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Person with ID '{person_id}' not found"
        )

    update_data = person_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_person, key, value)
            
    session.add(db_person)
    session.commit()
    session.refresh(db_person)
    return db_person

@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(
    person_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_person = session.get(Person, person_id)
    if not db_person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Person with ID '{person_id}' not found"
        )
    session.delete(db_person)
    session.commit()
    return None
