"""Tests for authentication endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "brand_new@example.com",
        "username": "brandnewuser",
        "password": "NewPass123",
    })
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["user"]["email"] == "brand_new@example.com"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, registered_user):
    email = registered_user["user"]["email"]
    resp = await client.post("/api/v1/auth/register", json={
        "email": email, "username": "another_user_dup", "password": "DupPass123"
    })
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "EMAIL_EXISTS"


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "weak@example.com", "username": "weakpwduser", "password": "short"
    })
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, registered_user):
    email = registered_user["user"]["email"]
    resp = await client.post("/api/v1/auth/login", json={
        "email": email, "password": "TestPass123"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()["data"]


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, registered_user):
    email = registered_user["user"]["email"]
    resp = await client.post("/api/v1/auth/login", json={
        "email": email, "password": "WrongPass999"
    })
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, registered_user, auth_headers):
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == registered_user["user"]["email"]


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": registered_user["refresh_token"]
    })
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_logout(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/logout", json={
        "refresh_token": registered_user["refresh_token"]
    })
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_change_password(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/auth/change-password", headers=auth_headers, json={
        "current_password": "TestPass123",
        "new_password": "NewTestPass456",
    })
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_forgot_password_always_succeeds(client: AsyncClient):
    resp = await client.post("/api/v1/auth/forgot-password", json={"email": "nobody@nowhere.com"})
    assert resp.status_code == 200
    assert resp.json()["success"] is True


@pytest.mark.asyncio
async def test_protected_without_token(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
