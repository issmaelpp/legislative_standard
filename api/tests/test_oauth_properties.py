"""Property-based tests for OAuth user model behavior.

**Feature: auth-security, Properties 20-21**

Requirements validated: 11.2, 11.3
"""

import uuid

from hypothesis import given, settings, HealthCheck, strategies as st

from app.models.user import User, OAuthProvider, Role

settings.register_profile("ci", max_examples=50, deadline=None)
settings.load_profile("ci")


@given(
    email=st.emails(),
    name=st.text(min_size=1, max_size=100) | st.none(),
    provider=st.sampled_from([OAuthProvider.GOOGLE, OAuthProvider.FACEBOOK, OAuthProvider.INSTAGRAM]),
)
def test_property_20_oauth_user_nullable_password(email: str, name: str | None, provider: OAuthProvider):
    """**Feature: auth-security, Property 20: OAuth User Nullable Password**
    For any user created via OAuth, hashed_password SHALL be nullable."""
    user = User(
        email=email,
        full_name=name,
        hashed_password=None,
        role=Role.CIUDADANO,
        oauth_provider=provider,
        is_active=True,
        is_superuser=False,
    )
    assert user.hashed_password is None
    assert user.oauth_provider != OAuthProvider.LOCAL


@given(
    email=st.emails(),
    name=st.text(min_size=1, max_size=100) | st.none(),
    provider=st.sampled_from([OAuthProvider.GOOGLE, OAuthProvider.FACEBOOK, OAuthProvider.INSTAGRAM]),
)
def test_property_21_oauth_user_uuid_generation(email: str, name: str | None, provider: OAuthProvider):
    """**Feature: auth-security, Property 21: OAuth User UUID Generation**
    For any user created via OAuth, the system SHALL generate a valid UUID as the user ID."""
    user = User(
        email=email,
        full_name=name,
        hashed_password=None,
        role=Role.CIUDADANO,
        oauth_provider=provider,
        is_active=True,
        is_superuser=False,
    )
    assert user.id is not None
    parsed = uuid.UUID(user.id)
    assert str(parsed) == user.id


def test_oauth_user_differs_from_local_user():
    """OAuth users have oauth_provider set to the social provider, not LOCAL."""
    oauth_user = User(
        email="oauth@test.com",
        hashed_password=None,
        oauth_provider=OAuthProvider.GOOGLE,
    )
    local_user = User(
        email="local@test.com",
        hashed_password="hashed_value",
        oauth_provider=OAuthProvider.LOCAL,
    )
    assert oauth_user.hashed_password is None
    assert local_user.hashed_password is not None
    assert oauth_user.oauth_provider == OAuthProvider.GOOGLE
    assert local_user.oauth_provider == OAuthProvider.LOCAL
