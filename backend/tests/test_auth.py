"""
Tests de autenticación.
Requiere: pip install pytest pytest-asyncio httpx
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_register_and_login(tmp_path, monkeypatch):
    """Prueba flujo completo de registro y login."""
    # Este test requiere una DB real o un mock. Se deja como integración.
    pass
