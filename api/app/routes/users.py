"""User management routes for administrative operations.

This module provides FastAPI routes for:
- GET /users: List all users (requires manage_users permission)
- GET /users/{user_id}: Get a specific user (requires manage_users permission)
- PUT /users/{user_id}: Update a user (requires manage_users permission)
- DELETE /users/{user_id}: Delete a user (requires manage_users permission)
- POST /users/{user_id}/deactivate: Deactivate a user (requires manage_users permission)

Requirements validated:
- 10.1: Admin can list users with pagination
- 10.2: Admin can update user role immediately
- 10.3: Admin can deactivate users
- 10.4: Non-admin access returns 403
- 10.5: Cannot delete last active administrator
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List
import logging

from app.db import get_session
from app.models.user import User, UserRead, UserUpdate, Role
from app.dependencies.auth import require_permission
from app.models.user import Permission

logger = logging.getLogger("auth")

router = APIRouter(prefix="/users", tags=["User Management"])


@router.get("/", response_model=List[UserRead])
def list_users(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.MANAGE_USERS))
):
    """List all users with pagination.

    Args:
        offset: Number of records to skip.
        limit: Maximum number of records to return.
        session: Database session.
        _user: Authenticated user with manage_users permission.

    Returns:
        List of User objects.

    Note:
        - Requirement 10.1: Admin can list all users with pagination.
        - Requirement 10.4: Non-admin access returns 403.
    """
    statement = select(User).offset(offset).limit(limit)
    users = session.exec(statement).all()
    return users


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.MANAGE_USERS))
):
    """Get a specific user by ID.

    Args:
        user_id: The UUID of the user to retrieve.
        session: Database session.
        _user: Authenticated user with manage_users permission.

    Returns:
        The User object.

    Raises:
        HTTPException: 404 if user not found.

    Note:
        - Requirement 10.4: Non-admin access returns 403.
    """
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID '{user_id}' not found"
        )
    return user


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: str,
    user_data: UserUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_permission(Permission.MANAGE_USERS))
):
    """Update a user's information.

    Args:
        user_id: The UUID of the user to update.
        user_data: The fields to update.
        session: Database session.
        _user: Authenticated user with manage_users permission.

    Returns:
        The updated User object.

    Raises:
        HTTPException: 404 if user not found.
        HTTPException: 400 if trying to remove last admin role.

    Note:
        - Requirement 10.2: Role update is applied immediately.
        - Requirement 10.4: Non-admin access returns 403.
        - Requirement 10.5: Cannot remove last admin role.
    """
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID '{user_id}' not found"
        )

    update_data = user_data.model_dump(exclude_unset=True)
    
    # Check if trying to change role from administrador
    if "role" in update_data and db_user.role == Role.ADMINISTRADOR:
        # Count active administrators
        statement = select(User).where(
            User.role == Role.ADMINISTRADOR,
            User.is_active == True
        )
        active_admins = session.exec(statement).all()
        
        # If this is the last admin and trying to change role, prevent it
        if len(active_admins) == 1 and update_data["role"] != Role.ADMINISTRADOR:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last active administrator's role"
            )
    
    # Check if trying to deactivate the last admin
    if "is_active" in update_data and update_data["is_active"] == False:
        if db_user.role == Role.ADMINISTRADOR:
            statement = select(User).where(
                User.role == Role.ADMINISTRADOR,
                User.is_active == True
            )
            active_admins = session.exec(statement).all()
            
            if len(active_admins) == 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot deactivate the last active administrator"
                )
    
    for key, value in update_data.items():
        if key == "password" and value:
            # Password should be hashed before storing
            from app.core.auth import AuthService
            auth_service = AuthService(session)
            db_user.hashed_password = auth_service.hash_password(value)
        else:
            setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    if "role" in update_data:
        logger.info(f"Admin action: {current_user.email} changed role of {db_user.email} to {update_data['role']}")
    if "is_active" in update_data and not update_data["is_active"]:
        logger.info(f"Admin action: {current_user.email} deactivated {db_user.email}")

    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_permission(Permission.MANAGE_USERS))
):
    """Delete a user.

    Args:
        user_id: The UUID of the user to delete.
        session: Database session.
        _user: Authenticated user with manage_users permission.

    Returns:
        None

    Raises:
        HTTPException: 404 if user not found.
        HTTPException: 400 if trying to delete last active admin.

    Note:
        - Requirement 10.4: Non-admin access returns 403.
        - Requirement 10.5: Cannot delete last active administrator.
    """
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID '{user_id}' not found"
        )
    
    # Check if this is the last active administrator
    if db_user.role == Role.ADMINISTRADOR and db_user.is_active:
        statement = select(User).where(
            User.role == Role.ADMINISTRADOR,
            User.is_active == True
        )
        active_admins = session.exec(statement).all()
        
        if len(active_admins) == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete the last active administrator"
            )
    
    session.delete(db_user)
    session.commit()
    logger.info(f"Admin action: {current_user.email} deleted user {db_user.email}")
    return None


@router.post("/{user_id}/deactivate", response_model=UserRead)
def deactivate_user(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_permission(Permission.MANAGE_USERS))
):
    """Deactivate a user account.

    Args:
        user_id: The UUID of the user to deactivate.
        session: Database session.
        _user: Authenticated user with manage_users permission.

    Returns:
        The deactivated User object.

    Raises:
        HTTPException: 404 if user not found.
        HTTPException: 400 if trying to deactivate last active admin.

    Note:
        - Requirement 10.3: Deactivated user cannot login.
        - Requirement 10.4: Non-admin access returns 403.
        - Requirement 10.5: Cannot deactivate last active administrator.
    """
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID '{user_id}' not found"
        )
    
    # Check if this is the last active administrator
    if db_user.role == Role.ADMINISTRADOR and db_user.is_active:
        statement = select(User).where(
            User.role == Role.ADMINISTRADOR,
            User.is_active == True
        )
        active_admins = session.exec(statement).all()
        
        if len(active_admins) == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot deactivate the last active administrator"
            )
    
    db_user.is_active = False
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    logger.info(f"Admin action: {current_user.email} deactivated {db_user.email}")
    return db_user
