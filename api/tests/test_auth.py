from __future__ import annotations
from fastapi.testclient import TestClient
from typing import Dict


class TestRegistration:
    def test_register_success(self, client: TestClient):
        r = client.post("/api/v1/auth/register", json={
            "email": "newuser@test.com",
            "password": "SecurePass123",
            "full_name": "New User"
        })
        assert r.status_code == 201
        data = r.json()
        assert data["email"] == "newuser@test.com"
        assert data["role"] == "ciudadano"
        assert data["is_active"] is True
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "dup@test.com",
            "password": "Password1"
        })
        r = client.post("/api/v1/auth/register", json={
            "email": "dup@test.com",
            "password": "AnotherPass1"
        })
        assert r.status_code == 400
        assert "already registered" in r.json()["detail"]

    def test_register_short_password(self, client: TestClient):
        r = client.post("/api/v1/auth/register", json={
            "email": "short@test.com",
            "password": "1234567"
        })
        assert r.status_code == 422

    def test_register_min_password_length(self, client: TestClient):
        r = client.post("/api/v1/auth/register", json={
            "email": "eight@test.com",
            "password": "Abcd1234"
        })
        assert r.status_code == 201


class TestLogin:
    def test_login_success(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "login@test.com",
            "password": "TestPass123"
        })
        r = client.post("/api/v1/auth/login", json={
            "email": "login@test.com",
            "password": "TestPass123"
        })
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "wrong@test.com",
            "password": "CorrectPass1"
        })
        r = client.post("/api/v1/auth/login", json={
            "email": "wrong@test.com",
            "password": "WrongPass1"
        })
        assert r.status_code == 401

    def test_login_nonexistent_user(self, client: TestClient):
        r = client.post("/api/v1/auth/login", json={
            "email": "noexist@test.com",
            "password": "SomePass1"
        })
        assert r.status_code == 401


class TestTokenRefresh:
    def test_refresh_valid_token(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "refresh@test.com",
            "password": "TestPass123"
        })
        login_r = client.post("/api/v1/auth/login", json={
            "email": "refresh@test.com",
            "password": "TestPass123"
        })
        refresh_token = login_r.json()["refresh_token"]

        r = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_refresh_invalid_token(self, client: TestClient):
        r = client.post("/api/v1/auth/refresh", json={
            "refresh_token": "invalid.token.here"
        })
        assert r.status_code == 401

    def test_refresh_missing_token(self, client: TestClient):
        r = client.post("/api/v1/auth/refresh")
        assert r.status_code == 401


class TestCurrentUser:
    def test_me_with_valid_token(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "me@test.com",
            "password": "TestPass123"
        })
        login_r = client.post("/api/v1/auth/login", json={
            "email": "me@test.com",
            "password": "TestPass123"
        })
        token = login_r.json()["access_token"]

        r = client.get("/api/v1/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == "me@test.com"

    def test_me_without_token(self, client: TestClient):
        r = client.get("/api/v1/auth/me")
        assert r.status_code == 401

    def test_me_with_invalid_token(self, client: TestClient):
        r = client.get("/api/v1/auth/me", headers={
            "Authorization": "Bearer invalid.token.here"
        })
        assert r.status_code == 401


class TestRBAC:
    def test_ciudadano_cannot_create(self, client: TestClient):
        client.post("/api/v1/auth/register", json={
            "email": "ciudadano@test.com",
            "password": "TestPass123"
        })
        login_r = client.post("/api/v1/auth/login", json={
            "email": "ciudadano@test.com",
            "password": "TestPass123"
        })
        token = login_r.json()["access_token"]

        r = client.post("/api/v1/people/", json={
            "name": "Should Fail"
        }, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 403

    def test_ciudadano_can_read(self, client: TestClient):
        r = client.get("/api/v1/people/")
        assert r.status_code == 200

    def test_endpoint_without_auth_returns_401(self, client: TestClient):
        r = client.post("/api/v1/people/", json={"name": "No Auth"})
        assert r.status_code == 401
