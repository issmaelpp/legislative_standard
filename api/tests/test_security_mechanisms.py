import pytest
from fastapi.testclient import TestClient
from typing import Dict
from unittest.mock import patch
from datetime import datetime, timedelta, timezone

from sqlmodel import select

from app.core.auth import AuthService
from app.models.user import User, Role


def _register_and_login(client: TestClient, session, email: str, password: str, role: Role = Role.CIUDADANO) -> Dict[str, str]:
    r = client.post("/api/v1/auth/register", json={
        "email": email, "password": password, "full_name": "Test User"
    })
    if r.status_code != 201:
        return {}
    if role != Role.CIUDADANO:
        user_id = r.json()["id"]
        user = session.get(User, user_id)
        user.role = role
        session.commit()
    login_r = client.post("/api/v1/auth/login", json={
        "email": email, "password": password
    })
    assert login_r.status_code == 200
    token = login_r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _make_ciudadano(client: TestClient, session, email: str) -> str:
    user_id = client.get("/api/v1/auth/me", headers=_register_and_login(client, email, "Test123456")).json()["id"]
    return user_id


class TestLockout:
    def test_lockout_after_5_failed_attempts(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "lockout@test.com", "password": "Lockout123"
        })
        for i in range(4):
            r = client.post("/api/v1/auth/login", json={
                "email": "lockout@test.com", "password": "WrongPass1"
            })
            assert r.status_code == 401, f"Attempt {i+1} expected 401 got {r.status_code}"

        r = client.post("/api/v1/auth/login", json={
            "email": "lockout@test.com", "password": "WrongPass1"
        })
        assert r.status_code == 423

    def test_successful_login_resets_counter(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "resetctr@test.com", "password": "ResetCtr123"
        })
        for _ in range(2):
            r = client.post("/api/v1/auth/login", json={
                "email": "resetctr@test.com", "password": "WrongPass1"
            })
            assert r.status_code == 401

        r = client.post("/api/v1/auth/login", json={
            "email": "resetctr@test.com", "password": "ResetCtr123"
        })
        assert r.status_code == 200

    def test_unlock_after_15_minutes(self, client: TestClient, session):
        client.post("/api/v1/auth/register", json={
            "email": "unlock@test.com", "password": "Unlock123"
        })
        for _ in range(5):
            client.post("/api/v1/auth/login", json={
                "email": "unlock@test.com", "password": "WrongPass1"
            })

        from sqlmodel import select
        user = session.exec(select(User).where(User.email == "unlock@test.com")).first()
        user.locked_until = datetime.now(timezone.utc) - timedelta(minutes=16)
        session.add(user)
        session.commit()

        r = client.post("/api/v1/auth/login", json={
            "email": "unlock@test.com", "password": "Unlock123"
        })
        assert r.status_code == 200


class TestForgotResetPassword:
    def test_forgot_password_always_200(self, client: TestClient):
        r = client.post("/api/v1/auth/forgot-password", json={
            "email": "nobody@test.com"
        })
        assert r.status_code == 200

    def test_reset_password_with_valid_token(self, client: TestClient, session):
        client.post("/api/v1/auth/register", json={
            "email": "resetok@test.com", "password": "OldPass123"
        })

        from app.core.auth import AuthService
        auth_svc = AuthService(session)

        user = session.exec(select(User).where(User.email == "resetok@test.com")).first()
        token_data = {
            "sub": user.email,
            "type": "password_reset",
            "user_id": user.id,
        }
        reset_token = auth_svc.security.create_access_token(
            token_data, expires_delta=timedelta(minutes=15)
        )

        r = client.post("/api/v1/auth/reset-password", json={
            "token": reset_token,
            "password": "NewPass123"
        })
        assert r.status_code == 200

        r = client.post("/api/v1/auth/login", json={
            "email": "resetok@test.com", "password": "NewPass123"
        })
        assert r.status_code == 200

    def test_reset_password_token_not_reusable(self, client: TestClient, session):
        client.post("/api/v1/auth/register", json={
            "email": "resetsingle@test.com", "password": "OldPass123"
        })

        user = session.exec(select(User).where(User.email == "resetsingle@test.com")).first()
        token_data = {"sub": user.email, "type": "password_reset", "user_id": user.id}
        auth_service = AuthService(session)
        reset_token = auth_service.security.create_access_token(token_data, expires_delta=timedelta(minutes=15))

        r1 = client.post("/api/v1/auth/reset-password", json={
            "token": reset_token, "password": "NewPass999"
        })
        assert r1.status_code == 200

        r_old = client.post("/api/v1/auth/login", json={
            "email": "resetsingle@test.com", "password": "OldPass123"
        })
        assert r_old.status_code == 401

    def test_reset_password_invalid_token(self, client: TestClient):
        r = client.post("/api/v1/auth/reset-password", json={
            "token": "invalid.token.here",
            "password": "NewPass123"
        })
        assert r.status_code == 400


class TestRBACNotAdmin:
    def test_user_list_rejects_legislator(self, client: TestClient, session):
        headers = _register_and_login(client, session, "leg@test.com", "Leg123456", role=Role.LEGISLADOR)
        r = client.get("/api/v1/users/", headers=headers)
        assert r.status_code == 403

    def test_users_list_accepts_admin(self, client: TestClient, session):
        headers = _register_and_login(client, session, "admintest@test.com", "Admin1234", role=Role.ADMINISTRADOR)
        r = client.get("/api/v1/users/", headers=headers)
        assert r.status_code == 200


class TestNotesAuthorization:
    def test_anonymous_gets_401_on_list(self, client: TestClient):
        r = client.get("/api/v1/notas/")
        assert r.status_code == 401

    def test_anonymous_gets_401_on_detail(self, client: TestClient):
        r = client.get("/api/v1/notas/fake-id-123")
        assert r.status_code == 401

    def test_ciudadano_gets_403_on_list(self, client: TestClient, session):
        headers = _register_and_login(client, session, "ciudadano2@test.com", "Ciudadano123")
        r = client.get("/api/v1/notas/", headers=headers)
        assert r.status_code == 403

    def test_staff_gets_200_on_list(self, client: TestClient, session):
        headers = _register_and_login(client, session, "staff5@test.com", "Staff12345", role=Role.EDITOR)
        r = client.get("/api/v1/notas/", headers=headers)
        assert r.status_code == 200

    def test_staff_gets_200_on_detail(self, client: TestClient, session):
        from app.models.organization import Organization
        org = Organization(id="sec-org", name="Sec Org", classification="LEGISLATURE")
        session.add(org)
        session.commit()

        headers = _register_and_login(client, session, "staff7@test.com", "Staff71234", role=Role.LEGISLADOR)
        r_note = client.post("/api/v1/notas/", json={
            "id": "sec-note-1",
            "citizen_name": "Staff Detail Test",
            "text": "Test content",
            "organization_id": "sec-org",
        }, headers=headers)
        assert r_note.status_code == 201
        note_id = r_note.json()["id"]

        r = client.get(f"/api/v1/notas/{note_id}", headers=headers)
        assert r.status_code == 200


class TestRateLimitTracking:
    def test_tracking_within_limit(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "rl-org", "name": "Rate Limit Org"
        }, headers=auth_headers)
        client.post("/api/v1/notas/", json={
            "id": "rl-note-1",
            "citizen_name": "RL Test",
            "text": "Rate limit test",
            "organization_id": "rl-org",
            "tracking_number": "NOTA-2026-0700",
        }, headers=auth_headers)

        for _ in range(5):
            r = client.get("/api/v1/notas/tracking/NOTA-2026-0700")
            assert r.status_code == 200

    def test_tracking_404(self, client: TestClient):
        r = client.get("/api/v1/notas/tracking/NOTA-9999-0000")
        assert r.status_code == 404

    def test_tracking_does_not_leak_private_fields(self, client: TestClient, auth_headers: Dict[str, str]):
        client.post("/api/v1/organizations/", json={
            "id": "rl-org2", "name": "Rate Limit Org 2"
        }, headers=auth_headers)
        client.post("/api/v1/notas/", json={
            "id": "rl-note-2",
            "citizen_name": "Privacy Test",
            "text": "Privacy check",
            "organization_id": "rl-org2",
            "tracking_number": "NOTA-2026-0701",
            "citizen_phone": "123456789",
            "citizen_document": "DNI-123",
            "internal_notes": "SECRET",
            "delivered_by_name": "Courier",
        }, headers=auth_headers)

        r = client.get("/api/v1/notas/tracking/NOTA-2026-0701")
        assert r.status_code == 200
        data = r.json()
        assert "citizen_phone" not in data
        assert "citizen_document" not in data
        assert "internal_notes" not in data
        assert "delivered_by_name" not in data