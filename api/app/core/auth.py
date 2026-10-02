"""Authentication service for user registration, login, and token management.

This module provides the AuthService class with methods for:
- User registration with email uniqueness validation
- User login with credential verification
- Refresh token exchange for new access tokens
- Current user extraction from JWT tokens
- Password hashing and verification wrappers

Requirements validated:
- 1.1: User registration with default role "ciudadano"
- 1.2: Duplicate email rejection (400)
- 1.4: Password hashing with bcrypt immediately on registration
- 1.5: Successful registration returns 201
- 2.1: Valid login returns access and refresh tokens
- 2.2: Invalid credentials return 401
- 2.3: Inactive user login returns 403
- 3.1: Valid refresh token returns new access token
- 3.2: Expired refresh token returns 401
- 3.3: Invalid refresh token returns 401
- 3.4: Inactive user refresh token rejection
- 4.1: Valid token returns current user
- 4.2: Invalid/expired token returns 401
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException, status
from jwt import ExpiredSignatureError, InvalidTokenError
from sqlmodel import Session, select

from app.config import settings
from app.core.security import SecurityUtils
from app.models.user import User, Role
from app.models.token import Token, TokenPair, AccessToken

logger = logging.getLogger("auth")


class AuthService:
    """Service class for authentication operations.

    This class handles all authentication-related operations including
    user registration, login, token management, and user retrieval.

    Attributes:
        session: SQLModel Session for database operations.
    """

    def __init__(self, session: Session):
        """Initialize AuthService with a database session.

        Args:
            session: SQLModel Session for database operations.
        """
        self.session = session
        self.security = SecurityUtils()

    def register(
        self,
        email: str,
        password: str,
        full_name: Optional[str] = None
    ) -> User:
        """Register a new user with email and password.

        Args:
            email: User's email address (must be unique).
            password: User's password (minimum 8 characters).
            full_name: Optional user's full name.

        Returns:
            The newly created User object.

        Raises:
            HTTPException: 400 if email already registered.
            HTTPException: 422 if password validation fails.

        Note:
            - Requirement 1.1: New users get role "ciudadano" by default.
            - Requirement 1.2: Duplicate email returns 400.
            - Requirement 1.4: Password is hashed immediately with bcrypt.
            - Requirement 1.5: Returns user on success (201 handled by route).
        """
        # Validate password strength
        is_valid, error_msg = self.security.validate_password_strength(password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=error_msg
            )

        # Check if email already exists
        existing_user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hash password and create user
        hashed_password = self.security.hash_password(password)

        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role=Role.CIUDADANO,  # Default role per Requirement 1.1
            is_active=True,
            is_superuser=False
        )

        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        return user

    def login(self, email: str, password: str) -> TokenPair:
        """Authenticate user and return JWT tokens.

        Args:
            email: User's email address.
            password: User's password.

        Returns:
            TokenPair containing access_token and refresh_token.

        Raises:
            HTTPException: 401 if credentials are invalid.
            HTTPException: 403 if user is inactive.
            HTTPException: 423 if account is locked.

        Note:
            - Requirement 2.1: Valid credentials return both tokens.
            - Requirement 2.2: Invalid credentials return 401.
            - Requirement 2.3: Inactive user returns 403.
            - Requirement 9.1-9.2: Lockout after 5 failed attempts for 15 minutes.
        """
        user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        if not user or not user.hashed_password:
            logger.info(f"Failed login attempt: user not found or OAuth-only - email={email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        if user.locked_until:
            if user.locked_until.tzinfo is None:
                user.locked_until = user.locked_until.replace(tzinfo=timezone.utc)
            if user.locked_until > datetime.now(timezone.utc):
                logger.warning(f"Login attempt on locked account: email={email}")
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail="Account is temporarily locked. Try again later."
                )
            else:
                user.locked_until = None
                user.failed_login_attempts = 0

        if not self.security.verify_password(password, user.hashed_password):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=15)
                logger.warning(f"Account locked after 5 failed attempts: email={email}")
                self.session.add(user)
                self.session.commit()
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail="Account locked due to too many failed attempts. Try again in 15 minutes."
                )
            self.session.add(user)
            self.session.commit()
            logger.info(f"Failed login attempt {user.failed_login_attempts}/5: email={email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )

        user.failed_login_attempts = 0
        user.locked_until = None
        self.session.add(user)
        self.session.commit()
        logger.info(f"Successful login: email={email}")
        return self.create_token_pair(user)

    def refresh_token(self, refresh_token: str) -> TokenPair:
        """Generate new access and refresh token pair, rotating the refresh token.

        Args:
            refresh_token: The current refresh token string.

        Returns:
            TokenPair containing new access_token and new refresh_token.

        Raises:
            HTTPException: 401 if refresh token is invalid, expired, or revoked.
            HTTPException: 403 if user is inactive.

        Note:
            - Old refresh token is revoked.
            - New refresh token is created and stored.
            - Reuse detection: if the presented token is already revoked,
              all user tokens are revoked (compromised chain).
        """
        stored_token = self.session.exec(
            select(Token).where(Token.token == refresh_token)
        ).first()

        if not stored_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        if stored_token.revoked:
            self.revoke_all_user_tokens(stored_token.user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        now = datetime.now(timezone.utc)
        expires_at = stored_token.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < now:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired"
            )

        user = self.session.exec(
            select(User).where(User.id == stored_token.user_id)
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )

        stored_token.revoked = True
        self.session.add(stored_token)
        self.session.commit()

        return self.create_token_pair(user)

    def get_current_user(self, token: str) -> User:
        """Extract and validate user from JWT access token.

        Args:
            token: The JWT access token string.

        Returns:
            The User object associated with the token.

        Raises:
            HTTPException: 401 if token is invalid or expired.
            HTTPException: 401 if user not found.

        Note:
            - Requirement 4.1: Valid token returns user data.
            - Requirement 4.2: Invalid/expired token returns 401.
        """
        try:
            payload = self.security.decode_token(token)
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        except InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )

        # Extract email from token
        email: str = payload.get("sub")
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )

        # Find user by email
        user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )

        return user

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash.

        This is a wrapper around SecurityUtils.verify_password for convenience.

        Args:
            plain_password: The plain text password to verify.
            hashed_password: The bcrypt hash to compare against.

        Returns:
            True if the password matches, False otherwise.
        """
        return self.security.verify_password(plain_password, hashed_password)

    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt.

        This is a wrapper around SecurityUtils.hash_password for convenience.

        Args:
            password: The plain text password to hash.

        Returns:
            The bcrypt hash of the password.
        """
        return self.security.hash_password(password)

    def create_token_pair(self, user: User) -> TokenPair:
        """Create access and refresh tokens for a user.

        Args:
            user: The User to generate tokens for.

        Returns:
            TokenPair containing access_token and refresh_token.
        """
        token_data = {
            "sub": user.email,
            "role": user.role.value
        }
        access_token = self.security.create_access_token(token_data)
        refresh_token = self.security.create_refresh_token({"sub": user.email})
        self._store_refresh_token(refresh_token, user.id)
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token
        )

    def _store_refresh_token(self, token: str, user_id: str) -> Token:
        """Store a refresh token in the database.

        Args:
            token: The refresh token string.
            user_id: The user ID associated with the token.

        Returns:
            The created Token object.
        """
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        stored_token = Token(
            token=token,
            user_id=user_id,
            expires_at=expires_at,
            revoked=False
        )

        self.session.add(stored_token)
        self.session.commit()
        self.session.refresh(stored_token)

        return stored_token

    def revoke_refresh_token(self, token: str) -> bool:
        """Revoke a refresh token.

        Args:
            token: The refresh token string to revoke.

        Returns:
            True if token was revoked, False if not found.
        """
        stored_token = self.session.exec(
            select(Token).where(Token.token == token)
        ).first()

        if not stored_token:
            return False

        stored_token.revoked = True
        self.session.add(stored_token)
        self.session.commit()

        return True

    def revoke_all_user_tokens(self, user_id: str) -> int:
        """Revoke all refresh tokens for a user.

        Args:
            user_id: The user ID whose tokens should be revoked.

        Returns:
            Number of tokens revoked.
        """
        tokens = self.session.exec(
            select(Token).where(Token.user_id == user_id, Token.revoked == False)
        ).all()

        count = 0
        for token in tokens:
            token.revoked = True
            self.session.add(token)
            count += 1

        self.session.commit()

        return count

    def forgot_password(self, email: str) -> dict:
        """Generate a password reset token for the given email.

        Always returns 200 to prevent email enumeration.

        Args:
            email: User's email address.

        Returns:
            Dictionary with success message (always 200).
        """
        user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        if user and user.hashed_password:
            token_data = {
                "sub": user.email,
                "type": "password_reset",
                "user_id": user.id,
            }
            reset_token = self.security.create_access_token(
                token_data,
                expires_delta=timedelta(minutes=15)
            )
            logger.info(f"Password reset token generated for email={email}")

        return {"detail": "If the email exists, a reset link has been sent."}

    def reset_password(self, token: str, new_password: str) -> dict:
        """Reset a user's password using a valid reset token.

        Args:
            token: The password reset JWT token.
            new_password: The new password.

        Returns:
            Dictionary with success message.

        Raises:
            HTTPException: 400 if token is invalid or expired.
            HTTPException: 422 if new password doesn't meet policy.
        """
        try:
            payload = self.security.decode_token(token)
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired"
            )
        except InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token"
            )

        if payload.get("type") != "password_reset":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token"
            )

        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token"
            )

        user = self.session.exec(
            select(User).where(User.id == user_id)
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset token"
            )

        is_valid, error_msg = self.security.validate_password_strength(new_password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=error_msg
            )

        user.hashed_password = self.security.hash_password(new_password)
        user.failed_login_attempts = 0
        user.locked_until = None
        self.revoke_all_user_tokens(user.id)
        self.session.add(user)
        self.session.commit()
        logger.info(f"Password reset successful for user_id={user.id}")
        return {"detail": "Password has been reset successfully."}
