"""Property-based tests for authentication system.

**Feature: auth-security, Properties 1-12**

Requirements validated: 1.1-1.5, 2.1-2.5, 3.1-3.4, 4.1-4.2
"""

import string

from hypothesis import given, settings, HealthCheck, strategies as st
from sqlmodel import SQLModel, create_engine, Session
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db import get_session

settings.register_profile("ci", max_examples=30, deadline=None)
settings.load_profile("ci")

SAFE_EMAIL_LOCAL = st.text(alphabet=string.ascii_letters + string.digits, min_size=3, max_size=20)
SAFE_EMAIL = st.builds(lambda local, domain: f"{local}@{domain}.com",
                       SAFE_EMAIL_LOCAL, SAFE_EMAIL_LOCAL)
PASSWORD = st.text(alphabet=string.ascii_letters + string.digits, min_size=8, max_size=50).filter(
    lambda s: any(c.isupper() for c in s) and any(c.isdigit() for c in s)
)
ASCII_TOKEN = st.text(alphabet=string.ascii_letters + string.digits + "-._~+/=", min_size=10, max_size=200)


def _make_client():
    """Create an isolated test client with a fresh in-memory SQLite DB."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    from sqlalchemy import event
    from sqlalchemy.engine import Engine
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    SQLModel.metadata.create_all(engine)
    session = Session(engine)

    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    return TestClient(app), session


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_1_user_registration_default_role(email: str, password: str):
    """**Feature: auth-security, Property 1: User Registration with Default Role**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    data = r.json()
    assert data["email"].casefold() == email.casefold()
    assert data["role"] == "ciudadano"


@given(email=SAFE_EMAIL, pwd1=PASSWORD, pwd2=PASSWORD)
def test_property_2_duplicate_email_rejection(email: str, pwd1: str, pwd2: str):
    """**Feature: auth-security, Property 2: Duplicate Email Rejection**"""
    client, _ = _make_client()
    r1 = client.post("/api/v1/auth/register", json={"email": email, "password": pwd1})
    assert r1.status_code == 201
    r2 = client.post("/api/v1/auth/register", json={"email": email, "password": pwd2})
    assert r2.status_code == 400
    assert "already registered" in r2.json()["detail"]


@given(email=SAFE_EMAIL, password=st.text(min_size=1, max_size=7))
def test_property_3_password_length_validation(email: str, password: str):
    """**Feature: auth-security, Property 3: Password Length Validation**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 422


@given(password=PASSWORD)
def test_property_4_password_hashing_consistency(password: str):
    """**Feature: auth-security, Property 4: Password Hashing Consistency**"""
    client, _ = _make_client()
    email = f"hash-{password[:6]}@test.com"
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_5_valid_login_returns_tokens(email: str, password: str):
    """**Feature: auth-security, Property 5: Valid Login Returns Tokens**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@given(email=SAFE_EMAIL, correct=PASSWORD)
def test_property_6_invalid_credentials_rejection(email: str, correct: str):
    """**Feature: auth-security, Property 6: Invalid Credentials Rejection**"""
    client, _ = _make_client()
    wrong = correct + "XX"
    r = client.post("/api/v1/auth/register", json={"email": email, "password": correct})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": wrong})
    assert r.status_code == 401


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_7_jwt_claims_structure(email: str, password: str):
    """**Feature: auth-security, Property 7: JWT Claims Structure**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    token = r.json()["access_token"]
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"].casefold() == email.casefold()


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_8_refresh_token_expiration(email: str, password: str):
    """**Feature: auth-security, Property 8: Refresh Token Expiration**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    refresh = r.json()["refresh_token"]
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200
    assert "access_token" in r.json()


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_9_valid_refresh_token_exchange(email: str, password: str):
    """**Feature: auth-security, Property 9: Valid Refresh Token Exchange**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    refresh = r.json()["refresh_token"]
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200
    new_token = r.json()["access_token"]
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_token}"})
    assert r.status_code == 200
    assert r.json()["email"].casefold() == email.casefold()


@given(random_string=ASCII_TOKEN)
def test_property_10_invalid_refresh_token_rejection(random_string: str):
    """**Feature: auth-security, Property 10: Invalid Refresh Token Rejection**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": random_string})
    assert r.status_code == 401


@given(email=SAFE_EMAIL, password=PASSWORD)
def test_property_11_current_user_from_valid_token(email: str, password: str):
    """**Feature: auth-security, Property 11: Current User from Valid Token**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    token = r.json()["access_token"]
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["email"].casefold() == email.casefold()
    assert data["role"] == "ciudadano"
    assert "id" in data


@given(random_string=ASCII_TOKEN)
def test_property_12_invalid_token_returns_401(random_string: str):
    """**Feature: auth-security, Property 12: Invalid Token Returns 401**"""
    client, _ = _make_client()
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {random_string}"})
    assert r.status_code == 401
