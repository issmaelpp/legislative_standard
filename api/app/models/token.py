from __future__ import annotations
from datetime import datetime
from sqlmodel import SQLModel, Field
from typing import Optional


class TokenBase(SQLModel):
    """Base model with common token fields."""
    token: str = Field(unique=True, index=True)
    user_id: str = Field(foreign_key="user.id")
    expires_at: datetime
    revoked: bool = Field(default=False)


class Token(TokenBase, table=True):
    """Token model for database storage - stores refresh tokens."""
    id: Optional[int] = Field(default=None, primary_key=True)


class TokenPair(SQLModel):
    """Model for login response with both access and refresh tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AccessToken(SQLModel):
    """Model for refresh token response with new access token."""
    access_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(SQLModel):
    """Model for refresh token request."""
    refresh_token: Optional[str] = None
