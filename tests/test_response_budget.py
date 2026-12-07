from __future__ import annotations

import httpx
import pytest

from json_api_forge import AsyncForgeClient, ForgeClient, ForgeResponseTooLarge


@pytest.mark.parametrize("client_type", [ForgeClient, AsyncForgeClient])
@pytest.mark.parametrize("value", [True, False, 1024.0, 1024.5, "1024", None])
def test_response_budget_rejects_coercion(client_type, value):
    with pytest.raises(TypeError, match="integer"):
        client_type("https://forge.test", max_response_bytes=value)


@pytest.mark.parametrize("client_type", [ForgeClient, AsyncForgeClient])
@pytest.mark.parametrize("value", [0, 1023, 64 * 1024 * 1024 + 1, 10**100])
def test_response_budget_bounds(client_type, value):
    with pytest.raises(ValueError, match="between"):
        client_type("https://forge.test", max_response_bytes=value)


@pytest.mark.parametrize("client_type", [ForgeClient, AsyncForgeClient])
@pytest.mark.parametrize("value, error", [(True, TypeError), (1024.0, TypeError), (1023, ValueError), (1024**3 + 1, ValueError)])
def test_invalid_ceiling(client_type, value, error):
    with pytest.raises(error):
        client_type("https://forge.test", max_response_bytes_ceiling=value)


def test_sync_overrides_validate_before_transport():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, content=b"x" * 2048)

    with ForgeClient(
        "https://forge.test", max_response_bytes=1024, max_response_bytes_ceiling=2048, transport=httpx.MockTransport(handler)
    ) as client:
        with pytest.raises(TypeError):
            client.request("GET", "data", max_response_bytes=2048.5)
        with pytest.raises(ValueError):
            client.request("GET", "data", max_response_bytes=2049)
        assert not calls
        with pytest.raises(ForgeResponseTooLarge):
            client.request("GET", "data", expect_json=False)
        assert len(client.request("GET", "data", max_response_bytes=2048, expect_json=False).data) == 2048


@pytest.mark.asyncio
async def test_async_overrides_validate_before_transport():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, content=b"x" * 2048)

    async with AsyncForgeClient(
        "https://forge.test", max_response_bytes=1024, max_response_bytes_ceiling=2048, transport=httpx.MockTransport(handler)
    ) as client:
        with pytest.raises(TypeError):
            await client.request("GET", "data", max_response_bytes=2048.5)
        with pytest.raises(ValueError):
            await client.request("GET", "data", max_response_bytes=2049)
        assert not calls
        with pytest.raises(ForgeResponseTooLarge):
            await client.request("GET", "data", expect_json=False)
        assert len((await client.request("GET", "data", max_response_bytes=2048, expect_json=False)).data) == 2048
