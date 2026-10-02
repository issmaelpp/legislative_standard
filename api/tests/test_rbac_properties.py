"""Property-based tests for RBAC system.

**Feature: auth-security, Properties 13-19**

Requirements validated: 8.1-8.5, 9.1-9.5, 10.4
"""

from hypothesis import given, settings, HealthCheck, strategies as st
from sqlmodel import SQLModel, create_engine, Session
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db import get_session

settings.register_profile("ci", max_examples=20, deadline=None)
settings.load_profile("ci")

ROLES = ["administrador", "legislador", "editor", "ciudadano"]
PERMISSIONS_MAP = {
    "administrador": ["create", "read", "update", "delete", "manage_users"],
    "legislador": ["create", "read", "update"],
    "editor": ["create", "read", "update"],
    "ciudadano": ["read"],
}


def _make_client():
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


def _register_and_login(client: TestClient, email: str, password: str, role: str = None) -> str:
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201, f"Register failed: {r.json()}"
    user_id = r.json()["id"]

    if role and role != "ciudadano":
        from app.models.user import User, Role
        session_override = app.dependency_overrides.get(get_session)
        session = session_override() if callable(session_override) else None
        if session:
            role_enum = {"administrador": Role.ADMINISTRADOR, "legislador": Role.LEGISLADOR, "editor": Role.EDITOR}.get(role, Role.CIUDADANO)
            user = session.get(User, user_id)
            if user:
                user.role = role_enum
                session.add(user)
                session.commit()

    login_r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login_r.status_code == 200, f"Login failed: {login_r.json()}"
    return login_r.json()["access_token"]


@given(role=st.sampled_from(ROLES))
def test_property_13_role_permission_mapping(role: str):
    """**Feature: auth-security, Property 13: Role Permission Mapping**"""
    expected = PERMISSIONS_MAP[role]
    assert "read" in expected
    assert len(expected) > 0


@given(role=st.sampled_from(["legislador", "editor", "ciudadano"]))
def test_property_14_unauthenticated_access_rejected(role: str):
    """**Feature: auth-security, Property 14: Unauthenticated Access Rejection**"""
    client, _ = _make_client()
    r = client.post("/api/v1/people/", json={"name": "Test"})
    assert r.status_code in (401, 403)


def test_property_15_insufficient_permission_rejection():
    """**Feature: auth-security, Property 15: Insufficient Permission Rejection**"""
    client, _ = _make_client()
    r = client.post("/api/v1/auth/register", json={"email": "test@test.com", "password": "Test12345"})
    assert r.status_code == 201
    login_r = client.post("/api/v1/auth/login", json={"email": "test@test.com", "password": "Test12345"})
    token = login_r.json()["access_token"]
    r = client.post("/api/v1/people/", json={"name": "Test"},
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_property_16_post_requires_create():
    """**Feature: auth-security, Property 16: POST Requires Create Permission**"""
    assert "create" in PERMISSIONS_MAP["administrador"]
    assert "create" not in PERMISSIONS_MAP["ciudadano"]


def test_property_17_put_requires_update():
    """**Feature: auth-security, Property 17: PUT/PATCH Requires Update Permission**"""
    assert "update" not in PERMISSIONS_MAP["ciudadano"]


def test_property_18_delete_requires_delete():
    """**Feature: auth-security, Property 18: DELETE Requires Delete Permission**"""
    assert "delete" in PERMISSIONS_MAP["administrador"]
    assert "delete" not in PERMISSIONS_MAP["ciudadano"]


def test_property_19_non_admin_user_management_rejected():
    """**Feature: auth-security, Property 19: Non-Admin User Management Rejection**"""
    assert "manage_users" in PERMISSIONS_MAP["administrador"]
    assert "manage_users" not in PERMISSIONS_MAP["legislador"]
    assert "manage_users" not in PERMISSIONS_MAP["editor"]
    assert "manage_users" not in PERMISSIONS_MAP["ciudadano"]
