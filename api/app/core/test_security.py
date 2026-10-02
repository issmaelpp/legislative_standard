"""Unit tests for security utilities.

Tests for:
- Password hashing with bcrypt
- Password verification
- JWT access token creation and decoding
- JWT refresh token creation and decoding
- Password strength validation

Requirements validated:
- 1.3: Password minimum length validation
- 1.4: Password hashing with bcrypt (cost 12)
- 2.4: JWT access token claims
- 2.5: JWT refresh token expiration
"""

from __future__ import annotations

from datetime import timedelta

import jwt
import pytest

from app.config import settings
from app.core.security import SecurityUtils


class TestPasswordHashing:
    """Tests for password hashing functionality."""

    def test_hash_password_returns_bcrypt_hash(self):
        """Test that hash_password returns a valid bcrypt hash."""
        password = "test_password_123"
        hashed = SecurityUtils.hash_password(password)

        # Bcrypt hashes start with $2b$ and contain the cost factor
        assert hashed.startswith("$2b$")
        assert hashed != password
        assert len(hashed) == 60  # Standard bcrypt hash length

    def test_hash_password_uses_cost_factor_12(self):
        """Test that hash_password uses cost factor 12 (Requirement 1.4)."""
        password = "test_password_123"
        hashed = SecurityUtils.hash_password(password)

        # Bcrypt hash format: $2b$XX$... where XX is the cost factor
        parts = hashed.split("$")
        assert parts[2] == "12"

    def test_hash_password_different_salts(self):
        """Test that same password produces different hashes (different salts)."""
        password = "same_password"
        hash1 = SecurityUtils.hash_password(password)
        hash2 = SecurityUtils.hash_password(password)

        assert hash1 != hash2

    def test_verify_password_correct(self):
        """Test that verify_password returns True for correct password."""
        password = "correct_password"
        hashed = SecurityUtils.hash_password(password)

        assert SecurityUtils.verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test that verify_password returns False for incorrect password."""
        password = "correct_password"
        wrong_password = "wrong_password"
        hashed = SecurityUtils.hash_password(password)

        assert SecurityUtils.verify_password(wrong_password, hashed) is False

    def test_verify_password_empty(self):
        """Test that verify_password handles empty passwords."""
        hashed = SecurityUtils.hash_password("real_password")
        assert SecurityUtils.verify_password("", hashed) is False


class TestAccessToken:
    """Tests for JWT access token functionality."""

    def test_create_access_token_includes_claims(self):
        """Test that access token includes required claims (Requirement 2.4)."""
        data = {"sub": "test@example.com", "role": "ciudadano"}
        token = SecurityUtils.create_access_token(data)

        payload = SecurityUtils.decode_token(token)

        assert payload["sub"] == "test@example.com"
        assert payload["role"] == "ciudadano"
        assert "exp" in payload

    def test_create_access_token_custom_expiration(self):
        """Test that custom expiration time is applied."""
        data = {"sub": "test@example.com"}
        custom_delta = timedelta(minutes=15)
        token = SecurityUtils.create_access_token(data, expires_delta=custom_delta)

        payload = SecurityUtils.decode_token(token)

        assert "exp" in payload
        # Verify token expires within reasonable range of custom time
        import time
        current_exp = time.time() + 15 * 60  # 15 minutes from now
        # Allow 10 second tolerance
        assert abs(payload["exp"] - current_exp) < 10

    def test_create_access_token_requires_sub(self):
        """Test that creating token without 'sub' claim raises error."""
        data = {"role": "ciudadano"}

        with pytest.raises(ValueError, match="'sub' claim"):
            SecurityUtils.create_access_token(data)

    def test_create_access_token_default_expiration_30_minutes(self):
        """Test that default expiration is 30 minutes (Requirement 2.4)."""
        data = {"sub": "test@example.com"}
        token = SecurityUtils.create_access_token(data)

        payload = SecurityUtils.decode_token(token)

        # Check expiration is approximately 30 minutes from now
        import time
        expected_exp = time.time() + 30 * 60
        assert abs(payload["exp"] - expected_exp) < 10

    def test_decode_token_expired_raises_error(self):
        """Test that decoding expired token raises error."""
        data = {"sub": "test@example.com"}
        # Create token that expired 1 second ago
        token = SecurityUtils.create_access_token(
            data,
            expires_delta=timedelta(seconds=-1)
        )

        with pytest.raises(jwt.ExpiredSignatureError):
            SecurityUtils.decode_token(token)

    def test_decode_token_invalid_raises_error(self):
        """Test that decoding invalid token raises error."""
        invalid_token = "invalid.token.string"

        with pytest.raises(jwt.InvalidTokenError):
            SecurityUtils.decode_token(invalid_token)

    def test_decode_token_wrong_secret_raises_error(self):
        """Test that token signed with wrong secret is rejected."""
        data = {"sub": "test@example.com"}
        # Sign with a different key
        wrong_token = jwt.encode(data, "wrong_secret", algorithm="HS256")

        with pytest.raises(jwt.InvalidTokenError):
            SecurityUtils.decode_token(wrong_token)


class TestRefreshToken:
    """Tests for JWT refresh token functionality."""

    def test_create_refresh_token_includes_claims(self):
        """Test that refresh token includes required claims."""
        data = {"sub": "test@example.com"}
        token = SecurityUtils.create_refresh_token(data)

        payload = SecurityUtils.decode_token(token)

        assert payload["sub"] == "test@example.com"
        assert payload["type"] == "refresh"
        assert "exp" in payload

    def test_create_refresh_token_requires_sub(self):
        """Test that creating refresh token without 'sub' claim raises error."""
        data = {"role": "ciudadano"}

        with pytest.raises(ValueError, match="'sub' claim"):
            SecurityUtils.create_refresh_token(data)

    def test_create_refresh_token_expiration_7_days(self):
        """Test that refresh token expires in 7 days (Requirement 2.5)."""
        data = {"sub": "test@example.com"}
        token = SecurityUtils.create_refresh_token(data)

        payload = SecurityUtils.decode_token(token)

        # Check expiration is approximately 7 days from now
        import time
        expected_exp = time.time() + 7 * 24 * 60 * 60  # 7 days in seconds
        # Allow 10 second tolerance
        assert abs(payload["exp"] - expected_exp) < 10


class TestPasswordStrength:
    """Tests for password strength validation."""

    def test_validate_password_strength_valid(self):
        """Test that valid password passes validation."""
        password = "valid_password_123"
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is True
        assert error == ""

    def test_validate_password_strength_exactly_8_chars(self):
        """Test that password with exactly 8 characters is valid."""
        password = "12345678"  # Exactly 8 characters
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is True
        assert error == ""

    def test_validate_password_strength_too_short(self):
        """Test that password shorter than 8 characters is rejected (Requirement 1.3)."""
        password = "short1"  # 6 characters
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is False
        assert "at least 8 characters" in error

    def test_validate_password_strength_7_chars_rejected(self):
        """Test that password with 7 characters is rejected."""
        password = "1234567"  # 7 characters
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is False

    def test_validate_password_strength_empty(self):
        """Test that empty password is rejected."""
        password = ""
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is False

    def test_validate_password_strength_very_long(self):
        """Test that very long password is accepted."""
        password = "a" * 1000  # 1000 characters
        is_valid, error = SecurityUtils.validate_password_strength(password)

        assert is_valid is True


class TestIntegration:
    """Integration tests combining multiple security utilities."""

    def test_full_password_workflow(self):
        """Test complete password hashing and verification workflow."""
        password = "user_password_123"

        # Hash password
        hashed = SecurityUtils.hash_password(password)

        # Verify correct password
        assert SecurityUtils.verify_password(password, hashed) is True

        # Verify wrong password
        assert SecurityUtils.verify_password("wrong_password", hashed) is False

    def test_full_token_workflow(self):
        """Test complete token creation and decoding workflow."""
        email = "user@example.com"
        role = "editor"

        # Create access token
        access_token = SecurityUtils.create_access_token({
            "sub": email,
            "role": role
        })

        # Create refresh token
        refresh_token = SecurityUtils.create_refresh_token({"sub": email})

        # Decode access token
        access_payload = SecurityUtils.decode_token(access_token)
        assert access_payload["sub"] == email
        assert access_payload["role"] == role

        # Decode refresh token
        refresh_payload = SecurityUtils.decode_token(refresh_token)
        assert refresh_payload["sub"] == email
        assert refresh_payload["type"] == "refresh"
