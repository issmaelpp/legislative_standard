from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.post import Post, PostCreate, PostRead
from app.models.organization import Organization
from app.models.area import Area
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=List[PostRead])
def read_posts(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    organization_id: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Post)
    if organization_id:
        statement = statement.where(Post.organization_id == organization_id)
    statement = statement.offset(offset).limit(limit)
    posts = session.exec(statement).all()
    return posts

@router.get("/{post_id}", response_model=PostRead)
def read_post(post_id: str, session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)):
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with ID '{post_id}' not found"
        )
    return post

@router.post("/", response_model=PostRead, status_code=status.HTTP_201_CREATED)
def create_post(
    post: PostCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    db_post = Post.model_validate(post)
    
    if not db_post.id:
        db_post.id = f"post-{uuid.uuid4().hex[:12]}"
        
    existing = session.get(Post, db_post.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Post with ID '{db_post.id}' already exists"
        )
        
    # Validate relationships
    org = session.get(Organization, db_post.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{db_post.organization_id}' does not exist"
        )
        
    if db_post.area_id:
        area = session.get(Area, db_post.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{db_post.area_id}' does not exist"
            )
            
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    return db_post

@router.put("/{post_id}", response_model=PostRead)
def update_post(
    post_id: str,
    post_data: PostCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_post = session.get(Post, post_id)
    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with ID '{post_id}' not found"
        )
        
    # Validate relationships
    org = session.get(Organization, post_data.organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Organization with ID '{post_data.organization_id}' does not exist"
        )
        
    if post_data.area_id:
        area = session.get(Area, post_data.area_id)
        if not area:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Area with ID '{post_data.area_id}' does not exist"
            )
            
    update_data = post_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_post, key, value)
        
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    return db_post

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_post = session.get(Post, post_id)
    if not db_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with ID '{post_id}' not found"
        )
    session.delete(db_post)
    session.commit()
    return None
