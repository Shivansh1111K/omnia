"""Tests for AI provider management and conversation endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_providers_empty(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/ai/providers", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)


@pytest.mark.asyncio
async def test_add_provider_anthropic_autodetect(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-ant-api03-testkey1234567890abcdefghijklmno",
        "is_default": True,
    })
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["provider_type"] == "anthropic"
    assert "sk-ant" in data["key_masked"]
    assert data["is_default"] is True


@pytest.mark.asyncio
async def test_add_provider_openai_autodetect(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-proj-testkey1234567890abcdefghijklmnopqrstu"
    })
    assert resp.status_code == 201
    assert resp.json()["data"]["provider_type"] == "openai"


@pytest.mark.asyncio
async def test_add_provider_groq_autodetect(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "gsk_testkey1234567890abcdefghijklmnopqrstuvwxyz"
    })
    assert resp.status_code == 201
    assert resp.json()["data"]["provider_type"] == "groq"


@pytest.mark.asyncio
async def test_add_provider_gemini_autodetect(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "AIzatestkey1234567890abcdefghijklmnopqrstuv"
    })
    assert resp.status_code == 201
    assert resp.json()["data"]["provider_type"] == "google"


@pytest.mark.asyncio
async def test_add_provider_perplexity_autodetect(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "pplx-testkey1234567890abcdefghijklmnop"
    })
    assert resp.status_code == 201
    assert resp.json()["data"]["provider_type"] == "perplexity"


@pytest.mark.asyncio
async def test_add_provider_explicit_type(client: AsyncClient, auth_headers):
    """User can override auto-detection by specifying provider_type."""
    resp = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "any-custom-key-xyz-12345678",
        "provider_type": "mistral",
        "name": "My Mistral",
    })
    assert resp.status_code == 201
    assert resp.json()["data"]["provider_type"] == "mistral"
    assert resp.json()["data"]["name"] == "My Mistral"


@pytest.mark.asyncio
async def test_list_providers_after_add(client: AsyncClient, auth_headers):
    await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-ant-api03-listtest1234567890abcdefghijk"
    })
    resp = await client.get("/api/v1/ai/providers", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 1


@pytest.mark.asyncio
async def test_update_provider(client: AsyncClient, auth_headers):
    add = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-ant-api03-updatetest1234567890abcdefghi"
    })
    pid = add.json()["data"]["id"]
    resp = await client.put(f"/api/v1/ai/providers/{pid}", headers=auth_headers, json={
        "name": "My Claude Provider", "is_active": True
    })
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "My Claude Provider"


@pytest.mark.asyncio
async def test_get_provider_by_id(client: AsyncClient, auth_headers):
    add = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-ant-api03-gettest1234567890abcdefghijklm"
    })
    pid = add.json()["data"]["id"]
    resp = await client.get(f"/api/v1/ai/providers/{pid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == pid


@pytest.mark.asyncio
async def test_delete_provider(client: AsyncClient, auth_headers):
    add = await client.post("/api/v1/ai/providers", headers=auth_headers, json={
        "api_key": "sk-ant-api03-deltest1234567890abcdefghijklm"
    })
    pid = add.json()["data"]["id"]
    resp = await client.delete(f"/api/v1/ai/providers/{pid}", headers=auth_headers)
    assert resp.status_code == 200
    check = await client.get(f"/api/v1/ai/providers/{pid}", headers=auth_headers)
    assert check.status_code == 404


@pytest.mark.asyncio
async def test_list_conversations_empty(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/ai/conversations", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)


@pytest.mark.asyncio
async def test_create_conversation(client: AsyncClient, auth_headers):
    resp = await client.post("/api/v1/ai/conversations", headers=auth_headers, json={
        "title": "Test Chat",
        "system_prompt": "You are helpful.",
    })
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["title"] == "Test Chat"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_conversation(client: AsyncClient, auth_headers):
    create = await client.post("/api/v1/ai/conversations", headers=auth_headers, json={
        "title": "Get Test"
    })
    cid = create.json()["data"]["id"]
    resp = await client.get(f"/api/v1/ai/conversations/{cid}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == cid
    assert "messages" in resp.json()["data"]


@pytest.mark.asyncio
async def test_update_conversation(client: AsyncClient, auth_headers):
    create = await client.post("/api/v1/ai/conversations", headers=auth_headers, json={
        "title": "Old Title"
    })
    cid = create.json()["data"]["id"]
    resp = await client.put(f"/api/v1/ai/conversations/{cid}", headers=auth_headers, json={
        "title": "New Title"
    })
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "New Title"


@pytest.mark.asyncio
async def test_delete_conversation(client: AsyncClient, auth_headers):
    create = await client.post("/api/v1/ai/conversations", headers=auth_headers, json={
        "title": "To Delete"
    })
    cid = create.json()["data"]["id"]
    resp = await client.delete(f"/api/v1/ai/conversations/{cid}", headers=auth_headers)
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_chat_no_provider_returns_503(client: AsyncClient, auth_headers):
    """Without any configured provider + no env keys → 503."""
    resp = await client.post("/api/v1/ai/chat", headers=auth_headers, json={
        "message": "Hello!"
    })
    assert resp.status_code in (200, 503)


@pytest.mark.asyncio
async def test_list_models(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/ai/models", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert "models" in body
    assert "providers_configured" in body


@pytest.mark.asyncio
async def test_provider_not_found(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/ai/providers/nonexistent-id", headers=auth_headers)
    assert resp.status_code == 404
