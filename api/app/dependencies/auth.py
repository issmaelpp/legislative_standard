"""Authentication dependencies for FastAPI endpoints.

This module provides FastAPI dependencies for extracting and validating
authenticated users from JWT tokens in the Authorization header.

Requirements validated:
- 2.3: Inactive user returns 403
- 4.1: Valid token returns current user
- 4.2: Invalid/expired token returns 401
- 4.3: Missing token returns 401 (handled by HTTPBearer)
"""

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session

from app.core.auth import AuthService
from app.db import get_session
from app.models.user import User


# HTTPBearer security scheme for extracting Bearer tokens
# auto_error=False to allow custom 401 handling
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    """Extract and validate the current user from a JWT access token.

    This dependency extracts the Bearer token from the Authorization header,
    validates it, and returns the associated user.

    Args:
        credentials: The HTTP Authorization credentials (Bearer token).
        session: Database session for user lookup.

    Returns:
        The User object associated with the valid token.

    Raises:
        HTTPException: 401 if token is invalid, expired, or user not found.
        HTTPException: 403 if user is inactive.

    Note:
        - Requirement 4.1: Valid token returns user data.
        - Requirement 4.2: Invalid/expired token returns 401.
        - Requirement 4.3: Missing token returns 401 (HTTPBearer handles this).
    """
    auth_service = AuthService(session)

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    user = auth_service.get_current_user(credentials.credentials)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )

    return user


async def get_current_user_unified(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    """Extract user from HttpOnly cookie (primary) or Bearer token (fallback).

    Priority:
    1. HttpOnly cookie (for web SPA)
    2. Bearer token (for mobile/native clients)

    Args:
        request: FastAPI Request for reading cookies.
        credentials: The HTTP Authorization credentials (Bearer token).
        session: Database session for user lookup.

    Returns:
        The User object associated with the valid token.

    Raises:
        HTTPException: 401 if no valid token found.
        HTTPException: 403 if user is inactive.
    """
    auth_service = AuthService(session)

    token = request.cookies.get("access_token")
    if token:
        try:
            user = auth_service.get_current_user(token)
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Inactive user"
                )
            return user
        except HTTPException:
            pass

    if credentials:
        user = auth_service.get_current_user(credentials.credentials)
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )
        return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated"
    )


async def get_current_active_user(
    current_user: User = Depends(get_current_user_unified)
) -> User:
    """Verify that the current user is active.

    This dependency builds on get_current_user to provide an additional
    explicit check that the user is active. While get_current_user already
    checks for inactive users, this dependency can be used for routes that
    need to explicitly document the active user requirement.

    Args:
        current_user: The User extracted by get_current_user.

    Returns:
        The User object if active.

    Raises:
        HTTPException: 403 if user is inactive.

    Note:
        - Requirement 2.3: Inactive user returns 403.
        - This is a convenience dependency that mirrors the check in
          get_current_user for explicit documentation purposes.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


from app.core.rbac import RBACService
from app.models.user import Permission, Role
import logging

logger = logging.getLogger("auth")

STAFF_ROLES = {Role.ADMINISTRADOR, Role.LEGISLADOR, Role.EDITOR}


async def require_staff(
    current_user: User = Depends(get_current_user_unified)
) -> User:
    if current_user.role not in STAFF_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de personal autorizado"
        )
    return current_user


async def get_current_user_optional(
    request: Request,
    session: Session = Depends(get_session)
) -> User | None:
    """Extract user from cookie or Bearer token without raising on failure.

    Returns None if no valid auth is found. Useful for endpoints that
    serve public data but may benefit from user context if authenticated.
    """
    auth_service = AuthService(session)

    token = request.cookies.get("access_token")
    if token:
        try:
            user = auth_service.get_current_user(token)
            if user.is_active:
                return user
        except HTTPException:
            pass

    credentials: HTTPAuthorizationCredentials | None = None
    try:
        from fastapi import Depends
    except ImportError:
        pass

    try:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]
            try:
                user = auth_service.get_current_user(token)
                if user.is_active:
                    return user
            except HTTPException:
                pass
    except Exception:
        pass

    return None


def require_permission(permission: Permission):
    """Factory that creates a dependency for checking user permission.

    This dependency factory returns a callable that verifies the current
    user has the required permission based on their role.

    Args:
        permission: The Permission required to access the endpoint.

    Returns:
        A dependency callable that validates the permission.

    Raises:
        HTTPException: 403 if user lacks the required permission.

    Example:
        @router.post("/users", dependencies=[Depends(require_permission(Permission.CREATE))])
        def create_user(): ...

    Note:
        - Requirement 8.4: Returns 403 with "Permission 'X' required".
        - Requirement 9.1-9.4: Used to protect POST, PUT, DELETE endpoints.
    """
    async def permission_checker(
        current_user: User = Depends(get_current_active_user),
        session: Session = Depends(get_session)
    ) -> User:
        rbac_service = RBACService(session)
        if not rbac_service.check_permission(current_user, permission):
            logger.warning(
                f"Permission denied: user={current_user.email} "
                f"role={current_user.role.value} "
                f"required={permission.value}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission.value}' required"
            )
        return current_user
    return permission_checker


def get_current_user_from_cookie(
    request: Request,
    session: Session = Depends(get_session)
) -> User | None:
    """Extract user from JWT stored in access_token cookie.

    Used by web template routes. Returns None if not authenticated.
    """
    token = request.cookies.get("access_token")
    if not token:
        return None

    auth_service = AuthService(session)
    try:
        user = auth_service.get_current_user(token)
        if not user.is_active:
            return None
        return user
    except HTTPException:
        return None
