from urllib.parse import urljoin

import httpx
import pytest
from httpx import AsyncClient

from src.settings.config import settings


@pytest.mark.asyncio
async def test_health_endpoint_http(base_url, test_client: AsyncClient):
    # Base URL for the API
    health_endpoint = urljoin(base_url, "/health")

    # Make HTTP request to health endpoint using httpx
    response = await test_client.get(health_endpoint)

    # Assert response status code and content
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "version": "1.0.0", "test-1": True}
