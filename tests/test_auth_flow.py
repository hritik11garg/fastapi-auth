import pytest
import asyncio
from httpx import AsyncClient
from app.main import app
import pytest_asyncio

@pytest.mark.asyncio
async def test_register_login_refresh_logout():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # register
        r = await ac.post("/api/v1/auth/register", json={"email":"testuser@example.com","password":"Test1234"})
        assert r.status_code == 201

        # login
        r = await ac.post("/api/v1/auth/token", data={"username":"testuser@example.com","password":"Test1234"})
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data and "refresh_token" in data
        access = data["access_token"]
        refresh = data["refresh_token"]

        # access protected /me
        r = await ac.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
        assert r.status_code == 200
        assert r.json().get("email") == "testuser@example.com"

        # refresh
        r = await ac.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
        assert r.status_code == 200
        data2 = r.json()
        assert "access_token" in data2 and "refresh_token" in data2

        # logout (revoke latest refresh)
        r = await ac.post("/api/v1/auth/logout", json={"refresh_token": data2["refresh_token"]})
        assert r.status_code == 204
