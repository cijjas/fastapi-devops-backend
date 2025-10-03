import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_f_health_get(test_client: AsyncClient):
    # Given

    # When
    resp = await test_client.get("/health")
    # Then
    assert resp.status_code == 200
    assert resp.json() == {"status": "healthy", "version": "1.0.0", "test-1": True}
