from __future__ import annotations
import os
import pytest
from sqlmodel import SQLModel, create_engine, Session
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from typing import Dict

os.environ["ENVIRONMENT"] = "testing"

from app.main import app
from app.db import get_session
from app.models import Person, Organization, Area, Post, Membership
from app.models import Motion, Event, VoteEvent, Vote, Count, Speech
from app.models import User, Role
from app.models import LegislativeStage, CommitteeReport, AgendaItem
from app.models import AttendanceRecord, Minutes
from app.models import CitizenNote, DocumentTemplate


TEST_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    from sqlalchemy import event
    from sqlalchemy.engine import Engine
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    import app.database.seed as seed_mod
    _original_engine = seed_mod.engine
    seed_mod.engine = engine

    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)
    seed_mod.engine = _original_engine

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app, headers={"X-Requested-With": "XMLHttpRequest"})
    yield client
    app.dependency_overrides.clear()

@pytest.fixture(name="auth_headers")
def auth_headers_fixture(client: TestClient, session: Session) -> Dict[str, str]:
    r = client.post("/api/v1/auth/register", json={
        "email": "admin@test.com",
        "password": "Admin123456",
        "full_name": "Test Admin"
    })
    assert r.status_code == 201
    user_id = r.json()["id"]

    user = session.get(User, user_id)
    user.role = Role.ADMINISTRADOR
    session.add(user)
    session.commit()

    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@test.com",
        "password": "Admin123456"
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
