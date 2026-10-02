"""OAuth service for social authentication.

This module provides the OAuthService class for handling OAuth flows
with external providers (Google, Facebook, Instagram).

Requirements validated:
- 5.1: OAuth flow initiation
- 5.2: OAuth callback handling
- 5.3: OAuth token verification
- 5.4: Existing user authentication
- 5.5: New user creation
- 5.6: Token generation on success
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
from urllib.parse import urlencode

import httpx
from sqlmodel import Session, select

from app.models.user import User, OAuthProvider, Role
from app.models.token import TokenPair
from app.models.oauth import OAuthState, OAuthUserInfo
from app.core.auth import AuthService
from app.config import settings


# Google OAuth endpoints
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

# Instagram OAuth endpoints (uses Facebook Graph API)
INSTAGRAM_AUTH_URL = "https://api.instagram.com/oauth/authorize"
INSTAGRAM_TOKEN_URL = "https://api.instagram.com/oauth/access_token"
INSTAGRAM_USERINFO_URL = "https://graph.instagram.com/me"

# Facebook OAuth endpoints
FACEBOOK_AUTH_URL = "https://www.facebook.com/v18.0/dialog/oauth"
FACEBOOK_TOKEN_URL = "https://graph.facebook.com/v18.0/oauth/access_token"
FACEBOOK_USERINFO_URL = "https://graph.facebook.com/v18.0/me"


class OAuthService:
    """Service for OAuth authentication operations.

    This service handles OAuth flows including state generation,
    user authentication/creation, and token generation.

    Attributes:
        session: Database session for user queries.
        provider: OAuth provider (google, facebook, instagram).
    """

    def __init__(self, session: Session, provider: OAuthProvider):
        """Initialize OAuthService with database session and provider.

        Args:
            session: SQLModel Session for database operations.
            provider: OAuth provider to use for authentication.
        """
        self.session = session
        self.provider = provider

    def generate_oauth_state(self) -> str:
        """Generate a secure random state for CSRF protection.

        Returns:
            A URL-safe random string for OAuth state.

        Note:
            The state is stored in the database for validation during callback.
        """
        return secrets.token_urlsafe(32)

    def store_oauth_state(self, state: str) -> OAuthState:
        """Store the OAuth state in the database.

        Args:
            state: The state string to store.

        Returns:
            The created OAuthState object.
        """
        oauth_state = OAuthState(
            state=state,
            provider=self.provider,
            created_at=datetime.now(timezone.utc),
            used=False
        )
        self.session.add(oauth_state)
        self.session.commit()
        self.session.refresh(oauth_state)
        return oauth_state

    def validate_oauth_state(self, state: str) -> bool:
        """Validate an OAuth state from callback.

        Args:
            state: The state string from the OAuth callback.

        Returns:
            True if the state is valid and unused, False otherwise.

        Note:
            Marks the state as used after validation to prevent replay attacks.
        """
        statement = select(OAuthState).where(
            OAuthState.state == state,
            OAuthState.provider == self.provider,
            OAuthState.used == False
        )
        oauth_state = self.session.exec(statement).first()
        
        if not oauth_state:
            return False
        
        # Check if state is expired (valid for 10 minutes)
        if datetime.now(timezone.utc) - oauth_state.created_at > timedelta(minutes=10):
            return False
        
        # Mark as used to prevent replay attacks
        oauth_state.used = True
        self.session.add(oauth_state)
        self.session.commit()
        
        return True

    def authenticate(self, user_info: OAuthUserInfo) -> TokenPair:
        """Authenticate or create a user from OAuth user info.

        Args:
            user_info: User information extracted from OAuth provider.

        Returns:
            TokenPair containing access and refresh tokens.

        Raises:
            ValueError: If user_info is invalid.

        Note:
            - If email exists, authenticates existing user.
            - If email doesn't exist, creates new user with OAuth data.
            - Requirement 5.4: Existing user authentication.
            - Requirement 5.5: New user creation.
            - Requirement 5.6: Token generation.
        """
        if not user_info.email:
            raise ValueError("Email is required from OAuth provider")

        # Check if user already exists
        statement = select(User).where(User.email == user_info.email)
        existing_user = self.session.exec(statement).first()

        if existing_user:
            # Update OAuth provider if different
            if existing_user.oauth_provider != user_info.provider:
                existing_user.oauth_provider = user_info.provider
                self.session.add(existing_user)
                self.session.commit()
                self.session.refresh(existing_user)

            return AuthService(self.session).create_token_pair(existing_user)

        # Create new user from OAuth info
        new_user = User(
            email=user_info.email,
            full_name=user_info.name,
            hashed_password=None,  # OAuth users don't have passwords
            role=Role.CIUDADANO,  # Default role
            oauth_provider=user_info.provider,
            is_active=True,
            is_superuser=False
        )
        
        self.session.add(new_user)
        self.session.commit()
        self.session.refresh(new_user)

        return AuthService(self.session).create_token_pair(new_user)

    def is_oauth_enabled(self) -> bool:
        """Check if this OAuth provider is enabled.

        Returns:
            True if the provider has valid credentials configured.
        """
        if self.provider == OAuthProvider.GOOGLE:
            return bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)
        elif self.provider == OAuthProvider.FACEBOOK:
            return bool(settings.FACEBOOK_CLIENT_ID and settings.FACEBOOK_CLIENT_SECRET)
        elif self.provider == OAuthProvider.INSTAGRAM:
            return bool(settings.INSTAGRAM_CLIENT_ID and settings.INSTAGRAM_CLIENT_SECRET)
        return False

    # =========================================================================
    # Google OAuth Methods
    # =========================================================================

    def get_google_authorization_url(self, state: str) -> str:
        """Generate Google OAuth authorization URL.

        Args:
            state: CSRF protection state string.

        Returns:
            Google OAuth authorization URL.

        Raises:
            ValueError: If Google OAuth is not configured.

        Note:
            Requirement 5.1: Redirects to Google authorization page.
            Uses openid+email+profile scopes for user info access.
        """
        if not self.is_oauth_enabled():
            raise ValueError("Google OAuth is not configured")

        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
            "prompt": "consent",
        }

        return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

    def exchange_google_code(self, code: str) -> dict:
        """Exchange Google authorization code for access token.

        Args:
            code: Authorization code from Google callback.

        Returns:
            Dictionary containing access_token, id_token, and other token data.

        Raises:
            ValueError: If Google OAuth is not configured.
            httpx.HTTPStatusError: If the token exchange fails.

        Note:
            Requirement 5.2: Receives callback with authorization code.
        """
        if not self.is_oauth_enabled():
            raise ValueError("Google OAuth is not configured")

        data = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.post(GOOGLE_TOKEN_URL, data=data)
            response.raise_for_status()
            return response.json()

    def verify_google_token(self, id_token_str: str) -> OAuthUserInfo:
        """Verify Google ID token cryptographically using google-auth library.

        Args:
            id_token_str: Google ID token string.

        Returns:
            OAuthUserInfo with user data extracted from the verified token.

        Raises:
            ValueError: If the token is invalid or required claims are missing.
            HTTPException: 401 if verification fails.

        Note:
            Requirement 6.1-6.2: Uses google.oauth2.id_token.verify_oauth2_token()
            for full cryptographic verification against Google's public keys.
        """
        from fastapi import HTTPException, status
        from google.oauth2 import id_token
        from google.auth.transport import requests as grequests

        try:
            idinfo = id_token.verify_oauth2_token(
                id_token_str,
                grequests.Request(),
                settings.GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=10
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid Google token: {e}"
            )

        if not idinfo.get("email_verified", False):
            raise ValueError("Google email not verified")

        email = idinfo.get("email")
        if not email:
            raise ValueError("Email not found in ID token")

        return OAuthUserInfo(
            provider=OAuthProvider.GOOGLE,
            provider_user_id=idinfo.get("sub", ""),
            email=email,
            name=idinfo.get("name"),
            picture=idinfo.get("picture"),
        )

    def get_google_user_info(self, access_token: str) -> OAuthUserInfo:
        """Get user information from Google using access token.

        This is an alternative method when you have an access token
        instead of an ID token.

        Args:
            access_token: Google access token.

        Returns:
            OAuthUserInfo with user data from Google userinfo endpoint.

        Raises:
            httpx.HTTPStatusError: If the request fails.
            ValueError: If required fields are missing.

        Note:
            Requirement 5.3: Verifies Google token and extracts user data.
        """
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            data = response.json()

        email = data.get("email")
        if not email:
            raise ValueError("Email not found in Google user info")

        return OAuthUserInfo(
            provider=OAuthProvider.GOOGLE,
            provider_user_id=data.get("sub", ""),
            email=email,
            name=data.get("name"),
            picture=data.get("picture"),
        )

    # =========================================================================
    # Facebook OAuth Methods
    # =========================================================================

    def get_facebook_authorization_url(self, state: str) -> str:
        """Generate Facebook OAuth authorization URL.

        Args:
            state: CSRF protection state string.

        Returns:
            Facebook OAuth authorization URL.

        Raises:
            ValueError: If Facebook OAuth is not configured.

        Note:
            Requirement 6.1: Redirects to Facebook authorization page.
        """
        if self.provider != OAuthProvider.FACEBOOK or not self.is_oauth_enabled():
            raise ValueError("Facebook OAuth is not configured")

        params = {
            "client_id": settings.FACEBOOK_CLIENT_ID,
            "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
            "response_type": "code",
            "scope": "email,public_profile",
            "state": state,
        }

        return f"{FACEBOOK_AUTH_URL}?{urlencode(params)}"

    def exchange_facebook_code(self, code: str) -> dict:
        """Exchange Facebook authorization code for access token.

        Args:
            code: Authorization code from Facebook callback.

        Returns:
            Dictionary containing access_token and other token data.

        Raises:
            ValueError: If Facebook OAuth is not configured.
            httpx.HTTPStatusError: If the token exchange fails.

        Note:
            Requirement 6.2: Receives callback with authorization code.
        """
        if self.provider != OAuthProvider.FACEBOOK or not self.is_oauth_enabled():
            raise ValueError("Facebook OAuth is not configured")

        params = {
            "client_id": settings.FACEBOOK_CLIENT_ID,
            "client_secret": settings.FACEBOOK_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.FACEBOOK_REDIRECT_URI,
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.get(FACEBOOK_TOKEN_URL, params=params)
            response.raise_for_status()
            return response.json()

    def verify_facebook_token(self, access_token: str) -> OAuthUserInfo:
        """Verify Facebook access token and get user information.

        Args:
            access_token: Facebook access token.

        Returns:
            OAuthUserInfo with user data from Facebook.

        Raises:
            httpx.HTTPStatusError: If the request fails.
            ValueError: If required fields are missing.

        Note:
            Requirement 6.3: Verifies Facebook token and extracts user data.
        """
        params = {
            "fields": "id,name,email,picture",
            "access_token": access_token,
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.get(FACEBOOK_USERINFO_URL, params=params)
            response.raise_for_status()
            data = response.json()

        email = data.get("email")
        if not email:
            raise ValueError("Email not found in Facebook user info")

        picture_url = None
        if "picture" in data and "data" in data["picture"]:
            picture_url = data["picture"]["data"].get("url")

        return OAuthUserInfo(
            provider=OAuthProvider.FACEBOOK,
            provider_user_id=data.get("id", ""),
            email=email,
            name=data.get("name"),
            picture=picture_url,
        )

    # =========================================================================
    # Instagram OAuth Methods
    # =========================================================================

    def get_instagram_authorization_url(self, state: str) -> str:
        """Generate Instagram OAuth authorization URL.

        Args:
            state: CSRF protection state string.

        Returns:
            Instagram OAuth authorization URL.

        Raises:
            ValueError: If Instagram OAuth is not configured.

        Note:
            Requirement 7.1: Redirects to Instagram authorization page.
        """
        if self.provider != OAuthProvider.INSTAGRAM or not self.is_oauth_enabled():
            raise ValueError("Instagram OAuth is not configured")

        params = {
            "client_id": settings.INSTAGRAM_CLIENT_ID,
            "redirect_uri": settings.INSTAGRAM_REDIRECT_URI,
            "response_type": "code",
            "scope": "user_profile,user_media",
            "state": state,
        }

        return f"{INSTAGRAM_AUTH_URL}?{urlencode(params)}"

    def exchange_instagram_code(self, code: str) -> dict:
        """Exchange Instagram authorization code for access token.

        Args:
            code: Authorization code from Instagram callback.

        Returns:
            Dictionary containing access_token and user_id.

        Raises:
            ValueError: If Instagram OAuth is not configured.
            httpx.HTTPStatusError: If the token exchange fails.

        Note:
            Requirement 7.2: Receives callback with authorization code.
        """
        if self.provider != OAuthProvider.INSTAGRAM or not self.is_oauth_enabled():
            raise ValueError("Instagram OAuth is not configured")

        data = {
            "client_id": settings.INSTAGRAM_CLIENT_ID,
            "client_secret": settings.INSTAGRAM_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.INSTAGRAM_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.post(INSTAGRAM_TOKEN_URL, data=data)
            response.raise_for_status()
            return response.json()

    def verify_instagram_token(self, access_token: str, user_id: str = None) -> OAuthUserInfo:
        """Verify Instagram access token and get user information.

        Args:
            access_token: Instagram access token.
            user_id: Optional user ID. If not provided, uses 'me'.

        Returns:
            OAuthUserInfo with user data from Instagram.

        Raises:
            httpx.HTTPStatusError: If the request fails.
            ValueError: If required fields are missing or token invalid.

        Note:
            Requirement 7.3: Verifies Instagram token and extracts user data.
            Instagram Basic Display API doesn't provide email by default.
            You need to handle this case - email may be None.
        """
        params = {
            "fields": "id,username,account_type,media_count",
            "access_token": access_token,
        }

        with httpx.Client(timeout=10.0) as client:
            response = client.get(INSTAGRAM_USERINFO_URL, params=params)
            
            # Handle invalid/expired token
            if response.status_code == 400:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Invalid or expired token")
                raise ValueError(f"Instagram token error: {error_msg}")
            
            response.raise_for_status()
            data = response.json()

        # Instagram Basic Display API doesn't provide email by default.
        # We use the Instagram user ID as the provider identifier.
        # Email will be required from the user separately.
        username = data.get("username")
        if not username:
            raise ValueError("Username not found in Instagram user info")

        ig_user_id = data.get("id", "")
        email = f"ig_{ig_user_id}@instagram.legislative.local"

        return OAuthUserInfo(
            provider=OAuthProvider.INSTAGRAM,
            provider_user_id=ig_user_id,
            email=email,
            name=username,  # Instagram doesn't provide real name in Basic Display
            picture=None,  # Would need additional API call
        )
