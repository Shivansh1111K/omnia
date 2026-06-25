"""Tests for user and dashboard endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_my_profile(client: AsyncClient, registered_user, auth_headers):
    resp = await client.get("/api/v1/users/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == registered_user["user"]["email"]


@pytest.mark.asyncio
async def test_update_profile(client: AsyncClient, auth_headers):
    resp = await client.put("/api/v1/users/me", headers=auth_headers, json={
        "full_name": "Updated Name",
        "bio": "Hello world",
    })
    assert resp.status_code == 200
    assert resp.json()["data"]["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_get_user_settings(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/users/me/settings", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "theme" in data
    assert "language" in data


@pytest.mark.asyncio
async def test_update_user_settings(client: AsyncClient, auth_headers):
    resp = await client.put("/api/v1/users/me/settings", headers=auth_headers, json={
        "theme": "dark", "language": "en", "sidebar_collapsed": True,
    })
    assert resp.status_code == 200
    assert resp.json()["data"]["theme"] == "dark"


@pytest.mark.asyncio
async def test_admin_list_users(client: AsyncClient, admin_headers):
    resp = await client.get("/api/v1/users", headers=admin_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert "total" in body


@pytest.mark.asyncio
async def test_non_admin_cannot_list_users(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/users", headers=auth_headers)
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_dashboard_stats(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/dashboard/stats", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "total_users" in data
    assert "total_conversations" in data
    assert "ai_providers_configured" in data


@pytest.mark.asyncio
async def test_dashboard_charts(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/dashboard/charts", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "messages_per_day" in data
    assert "tokens_per_day" in data


@pytest.mark.asyncio
async def test_dashboard_activity(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/dashboard/activity", headers=auth_headers)
    assert resp.status_code == 200
    assert "items" in resp.json()["data"]


@pytest.mark.asyncio
async def test_notifications_empty(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/notifications", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["success"] is True


@pytest.mark.asyncio
async def test_notification_unread_count(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/notifications/unread-count", headers=auth_headers)
    assert resp.status_code == 200
    assert "count" in resp.json()["data"]


@pytest.mark.asyncio
async def test_mark_all_notifications_read(client: AsyncClient, auth_headers):
    resp = await client.put("/api/v1/notifications/read-all", headers=auth_headers)
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_system_settings(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/settings", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["success"] is True
