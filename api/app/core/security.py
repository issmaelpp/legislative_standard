"""Security utilities for password hashing and JWT token management.

This module provides the SecurityUtils class with methods for:
- Password hashing and verification using bcrypt (cost factor 12)
- JWT access and refresh token creation and validation
- Password strength validation

Requirements validated:
- 1.3: Password minimum length validation (8 characters)
- 1.4: Password hashing with bcrypt
- 2.4: JWT access token claims (sub, role, exp)
- 2.5: JWT refresh token expiration (7 days)
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
import uuid

import bcrypt
import jwt

from app.config import settings


class SecurityUtils:
    """Utility class for security operations.

    All methods are static to allow use without instantiation.
    """

    # Bcrypt cost factor - 12 provides good security/performance balance
    BCRYPT_COST = 12

    # Minimum password length as per requirements
    MIN_PASSWORD_LENGTH = 8

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt.

        Args:
            password: The plain text password to hash.

        Returns:
            The bcrypt hash of the password as a string.

        Note:
            Uses cost factor 12 as specified in design document.
            Requirement 1.4: Passwords are hashed with bcrypt immediately.
        """
        salt = bcrypt.gensalt(rounds=SecurityUtils.BCRYPT_COST)
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its bcrypt hash.

        Args:
            plain_password: The plain text password to verify.
            hashed_password: The bcrypt hash to compare against.

        Returns:
            True if the password matches the hash, False otherwise.
        """
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )

    @staticmethod
    def create_access_token(
        data: dict[str, Any],
        expires_delta: timedelta | None = None
    ) -> str:
        """Create a JWT access token.

        Args:
            data: Dictionary of claims to include in the token.
                  Must contain 'sub' (email) and 'role'.
            expires_delta: Optional custom expiration time.
                          Defaults to ACCESS_TOKEN_EXPIRE_MINUTES from settings.

        Returns:
            Encoded JWT access token string.

        Raises:
            ValueError: If 'sub' claim is not provided.

        Note:
            Requirement 2.4: Access token includes sub (email), role, exp (30 min).
        """
        if "sub" not in data:
            raise ValueError("Token must include 'sub' claim (user email)")

        to_encode = data.copy()

        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )

        to_encode.update({"exp": expire})

        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm="HS256"
        )
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict[str, Any]) -> str:
        """Create a JWT refresh token.

        Args:
            data: Dictionary of claims to include in the token.
                  Must contain 'sub' (email).

        Returns:
            Encoded JWT refresh token string.

        Raises:
            ValueError: If 'sub' claim is not provided.

        Note:
            Requirement 2.5: Refresh token expiration is 7 days.
            A unique 'jti' claim is added to ensure each token is unique.
        """
        if "sub" not in data:
            raise ValueError("Token must include 'sub' claim (user email)")

        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        # Add unique identifier to ensure each refresh token is unique
        to_encode.update({"exp": expire, "type": "refresh", "jti": str(uuid.uuid4())})

        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm="HS256"
        )
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        """Decode and validate a JWT token.

        Args:
            token: The JWT token string to decode.

        Returns:
            Dictionary containing the token claims.

        Raises:
            jwt.ExpiredSignatureError: If the token has expired.
            jwt.InvalidTokenError: If the token is invalid or malformed.
        """
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload

    @staticmethod
    def validate_password_strength(password: str) -> tuple[bool, str]:
        """Validate that a password meets minimum strength requirements.

        Args:
            password: The password to validate.

        Returns:
            A tuple of (is_valid, error_message).
            If valid, error_message will be empty string.

        Note:
            Requirement 9.3: Password must be at least 8 characters,
            contain at least one uppercase letter, and one digit.
        """
        if len(password) < SecurityUtils.MIN_PASSWORD_LENGTH:
            return (
                False,
                f"Password must be at least {SecurityUtils.MIN_PASSWORD_LENGTH} characters"
            )
        if not any(c.isupper() for c in password):
            return (False, "Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in password):
            return (False, "Password must contain at least one digit")
        return (True, "")
