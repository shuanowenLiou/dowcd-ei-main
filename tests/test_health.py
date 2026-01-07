import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app

@pytest.mark.anyio
async def test_health():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as async_client:
        res = await async_client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}