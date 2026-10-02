"""Authentication routes for user registration, login, token refresh, and profile.

This module provides FastAPI routes for:
- POST /auth/register: User registration with email and password
- POST /auth/login: User login returning JWT tokens
- POST /auth/refresh: Token refresh using refresh token
- GET /auth/me: Get current authenticated user

Requirements validated:
- 1.1: User registration with default role "ciudadano"
- 1.2: Duplicate email rejection (400)
- 1.3: Password validation (min 8 characters)
- 1.4: Password hashing with bcrypt
- 1.5: Successful registration returns 201
- 2.1: Valid login returns access and refresh tokens
- 2.2: Invalid credentials return 401
- 2.3: Inactive user login returns 403
- 2.4: JWT claims structure (sub, role, exp)
- 2.5: Refresh token expiration (7 days)
- 3.1: Valid refresh token returns new access token
- 3.2: Expired refresh token returns 401
- 3.3: Invalid refresh token returns 401
- 3.4: Inactive user refresh token rejection
- 4.1: Valid token returns current user
- 4.2: Invalid/expired token returns 401
- 4.3: Missing token returns 401
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse, Response
from sqlmodel import Session

from app.config import settings
from app.core.auth import AuthService
from app.core.limiter import limiter
from app.db import get_session
from app.dependencies.auth import get_current_user, get_current_user_unified
from app.models.user import User, UserCreate, UserRead, UserLogin, ForgotPasswordRequest, ResetPasswordRequest
from app.models.token import TokenPair, AccessToken, RefreshTokenRequest


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Register a new user with email and password. New users are assigned the 'ciudadano' role by default.",
    responses={
        201: {"description": "User created successfully"},
        400: {"description": "Email already registered"},
        422: {"description": "Validation error (password too short, invalid email, etc.)"}
    }
)
@limiter.limit("3/hour")
def register(
    user_data: UserCreate,
    request: Request,
    session: Session = Depends(get_session)
) -> User:
    """Register a new user with email and password.

    Args:
        user_data: User registration data (email, password, full_name).
        session: Database session.

    Returns:
        The newly created User object.

    Raises:
        HTTPException: 400 if email already registered.
        HTTPException: 422 if password validation fails.

    Note:
        - Requirement 1.1: New users get role "ciudadano" by default.
        - Requirement 1.2: Duplicate email returns 400.
        - Requirement 1.3: Password must be at least 8 characters.
        - Requirement 1.4: Password is hashed immediately with bcrypt.
        - Requirement 1.5: Returns user with 201 status code.
    """
    auth_service = AuthService(session)
    return auth_service.register(
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name
    )


@router.post(
    "/login",
    response_model=TokenPair,
    summary="Login with credentials",
    description="Authenticate with email and password to receive JWT tokens.",
    responses={
        200: {"description": "Login successful, returns access and refresh tokens"},
        401: {"description": "Incorrect email or password"},
        403: {"description": "User account is inactive"}
    }
)
@limiter.limit("10/minute")
def login(
    user_data: UserLogin,
    request: Request,
    response: Response,
    session: Session = Depends(get_session)
) -> TokenPair:
    """Authenticate user and return JWT tokens + set HttpOnly cookies.

    Args:
        user_data: User login credentials (email, password).
        response: FastAPI Response object for setting cookies.
        session: Database session.

    Returns:
        TokenPair containing access_token and refresh_token.

    Raises:
        HTTPException: 401 if credentials are invalid.
        HTTPException: 403 if user is inactive.

    Note:
        - Requirement 2.1: Valid credentials return both tokens.
        - Requirement 2.2: Invalid credentials return 401.
        - Requirement 2.3: Inactive user returns 403.
        - Requirement 2.4: Access token contains sub (email), role, exp (30 min).
        - Requirement 2.5: Refresh token expires in 7 days.
        - Phase 1.1: Sets HttpOnly cookies for web SPA (mobile uses Bearer from JSON).
    """
    auth_service = AuthService(session)
    token_pair = auth_service.login(
        email=user_data.email,
        password=user_data.password
    )

    _set_auth_cookies(response, token_pair.access_token, token_pair.refresh_token)
    return token_pair


@router.post(
    "/refresh",
    response_model=TokenPair,
    summary="Refresh access token",
    description="Exchange a valid refresh token for a new access + refresh token pair.",
    responses={
        200: {"description": "New access + refresh tokens issued"},
        401: {"description": "Invalid or expired refresh token"},
        403: {"description": "User account is inactive"}
    }
)
@limiter.limit("20/minute")
def refresh_token(
    request: Request,
    response: Response,
    token_data: RefreshTokenRequest | None = None,
    session: Session = Depends(get_session)
) -> TokenPair:
    """Generate new token pair from refresh token (cookie or body).

    Args:
        request: FastAPI Request for reading cookies.
        response: FastAPI Response for setting new cookies.
        token_data: Optional JSON body with refresh_token (mobile fallback).
        session: Database session.

    Returns:
        TokenPair containing new access_token and new refresh_token.

    Raises:
        HTTPException: 401 if refresh token is invalid, expired, or revoked.
        HTTPException: 403 if user is inactive.

    Note:
        - Old refresh token is revoked, new one emitted.
        - Reuse detection: revoked token presented → all user tokens revoked.
    """
    refresh_token_value = request.cookies.get("refresh_token")

    if not refresh_token_value and token_data:
        refresh_token_value = token_data.refresh_token

    if not refresh_token_value:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    auth_service = AuthService(session)
    token_pair = auth_service.refresh_token(refresh_token_value)
    _set_auth_cookies(response, token_pair.access_token, token_pair.refresh_token)
    return token_pair


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get current user",
    description="Get the currently authenticated user's profile information.",
    responses={
        200: {"description": "Current user data"},
        401: {"description": "Not authenticated or invalid token"},
        403: {"description": "User account is inactive"}
    }
)
def get_me(
    current_user: User = Depends(get_current_user_unified)
) -> User:
    """Get the current authenticated user.

    Args:
        current_user: The authenticated User extracted from cookie or Bearer token.

    Returns:
        The current User object.

    Raises:
        HTTPException: 401 if token is invalid or expired.
        HTTPException: 403 if user is inactive.

    Note:
        - Requirement 4.1: Valid token returns user data.
        - Requirement 4.2: Invalid/expired token returns 401.
        - Requirement 4.3: Missing token returns 401 (handled by unified dependency).
        - Phase 1.1: Uses unified auth dependency (cookie first, Bearer fallback).
    """
    return current_user


@router.post(
    "/logout",
    summary="Logout and clear auth cookies",
    description="Clear HttpOnly cookies and revoke refresh tokens.",
    responses={
        200: {"description": "Logged out successfully"}
    }
)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_session)
):
    """Clear authentication cookies and revoke refresh token.

    Args:
        request: FastAPI Request for reading cookies.
        response: FastAPI Response for clearing cookies.
        session: Database session.

    Returns:
        JSON confirmation of logout.
    """
    refresh_token_value = request.cookies.get("refresh_token")
    if refresh_token_value:
        auth_service = AuthService(session)
        auth_service.revoke_refresh_token(refresh_token_value)

    _clear_auth_cookies(response)
    return {"detail": "Logged out successfully"}


@router.post(
    "/forgot-password",
    summary="Request password reset",
    description="Send a password reset link to the email if it exists. Always returns 200 to prevent email enumeration.",
    responses={
        200: {"description": "If email exists, a reset link has been sent"},
        429: {"description": "Too many requests"}
    }
)
@limiter.limit("3/hour")
def forgot_password(
    request_data: ForgotPasswordRequest,
    request: Request,
    session: Session = Depends(get_session)
):
    """Request a password reset for the given email.

    Args:
        request_data: Contains the user's email.
        session: Database session.

    Returns:
        Success message (always 200 regardless of whether email exists).
    """
    auth_service = AuthService(session)
    return auth_service.forgot_password(request_data.email)


@router.post(
    "/reset-password",
    summary="Reset password with token",
    description="Reset password using a valid reset token and new password.",
    responses={
        200: {"description": "Password reset successful"},
        400: {"description": "Invalid or expired reset token"},
        422: {"description": "Password doesn't meet policy requirements"}
    }
)
def reset_password(
    request_data: ResetPasswordRequest,
    session: Session = Depends(get_session)
):
    """Reset password using a valid reset token.

    Args:
        request_data: Contains the reset token and new password.
        session: Database session.

    Returns:
        Success message.

    Raises:
        HTTPException: 400 if token is invalid/expired.
        HTTPException: 422 if new password doesn't meet policy.
    """
    auth_service = AuthService(session)
    return auth_service.reset_password(request_data.token, request_data.password)


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str):
    cookie_kwargs = {
        "httponly": True,
        "samesite": "lax",
        "secure": settings.COOKIE_SECURE,
    }
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.COOKIE_ACCESS_MAX_AGE,
        path="/",
        **cookie_kwargs
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=settings.COOKIE_REFRESH_MAX_AGE,
        path=f"{settings.API_V1_STR}/auth",
        **cookie_kwargs
    )


def _clear_auth_cookies(response: Response):
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
    response.delete_cookie(
        key="refresh_token",
        path=f"{settings.API_V1_STR}/auth",
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
    )
