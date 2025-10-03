import pytest
from fastapi.testclient import TestClient


@pytest.mark.asyncio
async def test_health_endpoint(test_client: TestClient):
    response = await test_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "version": "1.0.0", "test-1": True}
