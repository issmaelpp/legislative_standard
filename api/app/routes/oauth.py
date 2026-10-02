"""OAuth routes for social authentication.

This module provides endpoints for OAuth authentication with:
- Google (Requirements 5.1-5.6)
- Facebook (Requirements 6.1-6.6)
- Instagram (Requirements 7.1-7.6)
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse, Response
from sqlmodel import Session

from app.config import settings
from app.db import get_session
from app.models.user import OAuthProvider
from app.core.oauth import OAuthService

router = APIRouter(prefix="/oauth", tags=["OAuth"])


@router.get("/providers")
def list_oauth_providers():
    """List enabled OAuth providers for the frontend login page."""
    providers = []
    if settings.google_oauth_enabled:
        providers.append({"id": "google", "name": "Google", "url": f"{settings.API_V1_STR}/oauth/google"})
    if settings.facebook_oauth_enabled:
        providers.append({"id": "facebook", "name": "Facebook", "url": f"{settings.API_V1_STR}/oauth/facebook"})
    if settings.OAUTH_INSTAGRAM_ENABLED and settings.instagram_oauth_enabled:
        providers.append({"id": "instagram", "name": "Instagram", "url": f"{settings.API_V1_STR}/oauth/instagram"})
    return {"providers": providers}


# =============================================================================
# Google OAuth Routes
# =============================================================================

@router.get("/google")
def google_oauth_start(
    session: Session = Depends(get_session)
):
    """Start Google OAuth flow.
    
    Redirects to Google authorization page.
    
    Requirements: 5.1
    """
    oauth_service = OAuthService(session, OAuthProvider.GOOGLE)
    
    if not oauth_service.is_oauth_enabled():
        raise HTTPException(status_code=503, detail="Google OAuth is not configured")
    
    # Generate and store state for CSRF protection
    state = oauth_service.generate_oauth_state()
    oauth_service.store_oauth_state(state)
    
    # Get authorization URL
    auth_url = oauth_service.get_google_authorization_url(state)
    
    return RedirectResponse(url=auth_url)


@router.get("/google/callback")
def google_oauth_callback(
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Handle Google OAuth callback.
    
    Exchanges code for tokens and authenticates/creates user.
    
    Requirements: 5.2, 5.3, 5.4, 5.5, 5.6
    """
    oauth_service = OAuthService(session, OAuthProvider.GOOGLE)
    
    # Handle user denial or error
    if error:
        raise HTTPException(status_code=400, detail=f"Google OAuth error: {error}")
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Validate state to prevent CSRF
    if not oauth_service.validate_oauth_state(state):
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    try:
        # Exchange code for tokens
        token_data = oauth_service.exchange_google_code(code)

        # Get ID token from response
        id_token = token_data.get("id_token")
        if not id_token:
            # Fallback to access token method
            access_token = token_data.get("access_token")
            user_info = oauth_service.get_google_user_info(access_token)
        else:
            # Verify ID token and extract user info
            user_info = oauth_service.verify_google_token(id_token)

        # Authenticate or create user
        tokens = oauth_service.authenticate(user_info)

        response = RedirectResponse(url=settings.FRONTEND_URL, status_code=302)
        _set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Google OAuth failed: {str(e)}")


# =============================================================================
# Facebook OAuth Routes
# =============================================================================

@router.get("/facebook")
def facebook_oauth_start(
    session: Session = Depends(get_session)
):
    """Start Facebook OAuth flow.
    
    Redirects to Facebook authorization page.
    
    Requirements: 6.1
    """
    oauth_service = OAuthService(session, OAuthProvider.FACEBOOK)
    
    if not oauth_service.is_oauth_enabled():
        raise HTTPException(status_code=503, detail="Facebook OAuth is not configured")
    
    # Generate and store state for CSRF protection
    state = oauth_service.generate_oauth_state()
    oauth_service.store_oauth_state(state)
    
    # Get authorization URL
    auth_url = oauth_service.get_facebook_authorization_url(state)
    
    return RedirectResponse(url=auth_url)


@router.get("/facebook/callback")
def facebook_oauth_callback(
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    error_reason: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Handle Facebook OAuth callback.
    
    Exchanges code for tokens and authenticates/creates user.
    
    Requirements: 6.2, 6.3, 6.4, 6.5, 6.6
    """
    oauth_service = OAuthService(session, OAuthProvider.FACEBOOK)
    
    # Handle user denial or error
    if error:
        error_detail = f"Facebook OAuth error: {error}"
        if error_reason:
            error_detail += f" (reason: {error_reason})"
        raise HTTPException(status_code=400, detail=error_detail)
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Validate state to prevent CSRF
    if not oauth_service.validate_oauth_state(state):
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    try:
        # Exchange code for access token
        token_data = oauth_service.exchange_facebook_code(code)
        access_token = token_data.get("access_token")

        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received from Facebook")

        # Verify token and get user info
        user_info = oauth_service.verify_facebook_token(access_token)

        # Authenticate or create user
        tokens = oauth_service.authenticate(user_info)

        response = RedirectResponse(url=settings.FRONTEND_URL, status_code=302)
        _set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
        return response

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Facebook OAuth failed: {str(e)}")


# =============================================================================
# Instagram OAuth Routes
# =============================================================================

@router.get("/instagram")
def instagram_oauth_start(
    session: Session = Depends(get_session)
):
    """Start Instagram OAuth flow.
    
    Redirects to Instagram authorization page.
    
    Requirements: 7.1
    """
    oauth_service = OAuthService(session, OAuthProvider.INSTAGRAM)
    
    if not settings.OAUTH_INSTAGRAM_ENABLED or not oauth_service.is_oauth_enabled():
        raise HTTPException(status_code=503, detail="Instagram OAuth is not available")
    
    # Generate and store state for CSRF protection
    state = oauth_service.generate_oauth_state()
    oauth_service.store_oauth_state(state)
    
    # Get authorization URL
    auth_url = oauth_service.get_instagram_authorization_url(state)
    
    return RedirectResponse(url=auth_url)


@router.get("/instagram/callback")
def instagram_oauth_callback(
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    error_reason: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Handle Instagram OAuth callback.
    
    Exchanges code for tokens and authenticates/creates user.
    
    Requirements: 7.2, 7.3, 7.4, 7.5, 7.6
    """
    oauth_service = OAuthService(session, OAuthProvider.INSTAGRAM)
    
    if not settings.OAUTH_INSTAGRAM_ENABLED or not oauth_service.is_oauth_enabled():
        raise HTTPException(status_code=503, detail="Instagram OAuth is not available")
    if error:
        error_detail = f"Instagram OAuth error: {error}"
        if error_reason:
            error_detail += f" (reason: {error_reason})"
        raise HTTPException(status_code=400, detail=error_detail)
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Validate state to prevent CSRF
    if not oauth_service.validate_oauth_state(state):
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    try:
        # Exchange code for access token
        token_data = oauth_service.exchange_instagram_code(code)
        access_token = token_data.get("access_token")
        user_id = token_data.get("user_id")
        
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received from Instagram")
        
        # Verify token and get user info
        user_info = oauth_service.verify_instagram_token(access_token, user_id)
        
        # Authenticate or create user
        tokens = oauth_service.authenticate(user_info)

        response = RedirectResponse(url=settings.FRONTEND_URL, status_code=302)
        _set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
        return response

    except ValueError as e:
        # Handle invalid/expired token
        if "token error" in str(e).lower():
            raise HTTPException(status_code=400, detail=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Instagram OAuth failed: {str(e)}")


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
