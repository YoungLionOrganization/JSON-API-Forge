"""Run outside the checkout in the Python 3.13 distribution job."""

import asyncio
import sys
from importlib.metadata import distribution
from pathlib import Path
from typing import assert_type

import httpx

import json_api_forge as sdk
from json_api_forge.integrations import AsyncDDMForgeClient, DDMForgeClient, ddm_available


def respond(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/health"
    return httpx.Response(200, json={"ok": True}, headers={"X-Request-ID": "installed"})


def check_response(response: sdk.ForgeResponse[sdk.JsonObject]) -> None:
    assert_type(response.data, sdk.JsonObject)
    assert response.data == {"ok": True}
    assert response.request_id == "installed"


async def check_async(with_ddm: bool) -> None:
    async with sdk.AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(respond)) as client:
        check_response(assert_type(await client.health(), sdk.ForgeResponse[sdk.JsonObject]))
        if with_ddm:
            result = await AsyncDDMForgeClient(client).request("GET", "health")
            assert result.data.to_dict() == {"ok": True}
            assert result.request_id == "installed"


def main() -> None:
    package = distribution("json-api-forge-client")
    root = Path(sdk.__file__).resolve().parent
    assert root.is_relative_to(Path(sys.prefix).resolve())
    assert root == Path(str(package.locate_file("json_api_forge"))).resolve()
    assert (root / "py.typed").is_file()
    assert sdk.__version__ == package.version == "0.5.2"
    assert sdk.__all__ and all(hasattr(sdk, name) for name in sdk.__all__)
    assert isinstance(sdk.EditorControlPlaneClient, type) and isinstance(sdk.AsyncEditorControlPlaneClient, type)
    assert "YoungLion" not in sys.modules
    with_ddm = sys.argv[1] == "ddm"
    assert ddm_available() == with_ddm
    with sdk.ForgeClient("https://forge.test", transport=httpx.MockTransport(respond)) as client:
        check_response(assert_type(client.health(), sdk.ForgeResponse[sdk.JsonObject]))
        if with_ddm:
            result = DDMForgeClient(client).request("GET", "health")
            assert result.data.to_dict() == {"ok": True}
            assert result.request_id == "installed"
    asyncio.run(check_async(with_ddm))


if __name__ == "__main__":
    main()
