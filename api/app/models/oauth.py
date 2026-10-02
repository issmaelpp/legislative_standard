"""OAuth models for social authentication.

This module provides models for:
- OAuthState: Stores OAuth state parameters for CSRF protection
- OAuthUserInfo: Information extracted from OAuth provider

Requirements validated:
- 5.1: OAuth flow initiation
- 5.2: OAuth callback handling
- 5.3: OAuth token verification
"""
from __future__ import annotations

from datetime import datetime, timezone
from sqlmodel import SQLModel, Field
from typing import Optional

from app.models.user import OAuthProvider


class OAuthState(SQLModel, table=True):
    """Stores OAuth state parameters for CSRF protection.
    
    This model stores the state parameter generated during OAuth flow
    initiation and validates it during callback to prevent CSRF attacks.
    
    Attributes:
        id: Primary key.
        state: Unique state string for CSRF protection.
        provider: OAuth provider (google, facebook, instagram).
        created_at: Timestamp when the state was created.
        used: Whether this state has been used (prevents replay attacks).
    """
    
    id: Optional[int] = Field(default=None, primary_key=True)
    state: str = Field(unique=True, index=True)
    provider: OAuthProvider
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    used: bool = Field(default=False)


class OAuthStateCreate(SQLModel):
    """Model for creating a new OAuth state."""
    state: str
    provider: OAuthProvider


class OAuthUserInfo(SQLModel):
    """Information extracted from OAuth provider.
    
    This model represents the user information extracted from an OAuth
    provider's token after successful authentication.
    
    Attributes:
        provider: OAuth provider (google, facebook, instagram).
        provider_user_id: Unique user ID from the OAuth provider.
        email: User's email address from the provider.
        name: User's display name (optional).
        picture: URL to user's profile picture (optional).
    """
    
    provider: OAuthProvider
    provider_user_id: str
    email: str
    name: Optional[str] = None
    picture: Optional[str] = None
