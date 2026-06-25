"""Pytest configuration and shared fixtures."""
from __future__ import annotations
import asyncio
import uuid
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite+aiosqlite:///./test.db"
engine_test = create_async_engine(TEST_DB_URL, echo=False)
TestingSessionLocal = async_sessionmaker(engine_test, expire_on_commit=False)

async def override_get_db():
    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_db():
    from app.models import user, token, ai_provider, conversation, notification, audit_log, file  # noqa
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    import os
    try:
        os.unlink("./test.db")
    except FileNotFoundError:
        pass

@pytest_asyncio.fixture
async def client() -> AsyncClient:
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict:
    uid = uuid.uuid4().hex[:8]
    resp = await client.post("/api/v1/auth/register", json={
        "email": f"user_{uid}@example.com",
        "username": f"user_{uid}",
        "password": "TestPass123",
        "full_name": "Test User",
    })
    assert resp.status_code == 201, f"Register failed: {resp.text}"
    return resp.json()["data"]

@pytest_asyncio.fixture
async def auth_headers(registered_user: dict) -> dict:
    return {"Authorization": f"Bearer {registered_user['access_token']}"}

@pytest_asyncio.fixture
async def admin_headers(client: AsyncClient) -> dict:
    uid = uuid.uuid4().hex[:8]
    resp = await client.post("/api/v1/auth/register", json={
        "email": f"admin_{uid}@example.com",
        "username": f"admin_{uid}",
        "password": "AdminPass123",
        "full_name": "Admin User",
    })
    data = resp.json()["data"]
    user_id = data["user"]["id"]
    async with TestingSessionLocal() as session:
        from sqlalchemy import update
        from app.models.user import User, UserRole
        await session.execute(
            update(User).where(User.id == user_id)
            .values(role=UserRole.ADMIN, is_superuser=True)
        )
        await session.commit()
    resp2 = await client.post("/api/v1/auth/login", json={
        "email": f"admin_{uid}@example.com", "password": "AdminPass123"
    })
    token = resp2.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}
