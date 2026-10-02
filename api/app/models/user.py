from __future__ import annotations
from datetime import datetime
from sqlmodel import SQLModel, Field
from typing import Optional
from enum import Enum
from pydantic import EmailStr
import uuid


class Role(str, Enum):
    """User roles for RBAC system."""
    ADMINISTRADOR = "administrador"
    LEGISLADOR = "legislador"
    EDITOR = "editor"
    CIUDADANO = "ciudadano"


class Permission(str, Enum):
    """Permissions that can be assigned to roles."""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    MANAGE_USERS = "manage_users"


class OAuthProvider(str, Enum):
    """OAuth providers supported by the system."""
    LOCAL = "local"
    GOOGLE = "google"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"


# Role-Permission mapping
ROLE_PERMISSIONS: dict[Role, list[Permission]] = {
    Role.ADMINISTRADOR: [
        Permission.CREATE, Permission.READ, Permission.UPDATE,
        Permission.DELETE, Permission.MANAGE_USERS
    ],
    Role.LEGISLADOR: [Permission.CREATE, Permission.READ, Permission.UPDATE],
    Role.EDITOR: [Permission.CREATE, Permission.READ, Permission.UPDATE],
    Role.CIUDADANO: [Permission.READ],
}


class UserBase(SQLModel):
    """Base model with common user fields."""
    email: EmailStr = Field(unique=True, index=True)
    full_name: Optional[str] = Field(default=None, max_length=200)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    role: Role = Field(default=Role.CIUDADANO)
    oauth_provider: OAuthProvider = Field(default=OAuthProvider.LOCAL)


class User(UserBase, table=True):
    """User model for database storage."""
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True
    )
    hashed_password: Optional[str] = Field(default=None, nullable=True)
    failed_login_attempts: int = Field(default=0)
    locked_until: Optional[datetime] = Field(default=None, nullable=True)


class UserCreate(SQLModel):
    """Model for user registration input."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: Optional[str] = None


class UserRead(SQLModel):
    """Model for user response output."""
    id: str
    email: str
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool
    role: Role
    oauth_provider: OAuthProvider


class UserUpdate(SQLModel):
    """Model for user update input."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    role: Optional[Role] = None

class UserLogin(SQLModel):
    """Model for login credentials."""
    email: EmailStr
    password: str


class ForgotPasswordRequest(SQLModel):
    """Model for forgot password request."""
    email: EmailStr


class ResetPasswordRequest(SQLModel):
    """Model for password reset with token."""
    token: str = Field(min_length=1)
    password: str = Field(min_length=8, max_length=128)
