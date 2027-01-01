import httpx
import pytest

from json_api_forge import AsyncEditorControlPlaneClient, AsyncForgeClient, EditorControlPlaneClient, ForgeClient


@pytest.mark.parametrize("async_mode", [False, True])
@pytest.mark.parametrize(
    "kwargs, expected, media",
    [
        ({}, b"", None),
        ({"json_body": None}, b"null", "application/json"),
        ({"json_body": {}}, b"{}", "application/json"),
        ({"json_body": False}, b"false", "application/json"),
        ({"json_body": 0}, b"0", "application/json"),
        ({"json_body": None, "headers": {"content-type": "application/merge-patch+json"}}, b"null", "application/merge-patch+json"),
    ],
)
async def test_json_request_representation(async_mode, kwargs, expected, media):
    sent = []

    def capture(request):
        sent.append((request.content, request.headers.get_list("Content-Type"), request.headers.get("Content-Length")))
        return httpx.Response(200, json={})

    transport = httpx.MockTransport(capture)
    if async_mode:
        async with AsyncForgeClient("https://forge.test", transport=transport) as client:
            await client.request("POST", "items", **kwargs)
    else:
        with ForgeClient("https://forge.test", transport=transport) as client:
            client.request("POST", "items", **kwargs)
    assert sent == [(expected, [media] if media else [], str(len(expected)))]


@pytest.mark.parametrize("async_mode", [False, True])
async def test_null_is_incompatible_with_multipart(async_mode):
    transport = httpx.MockTransport(lambda request: pytest.fail("unexpected I/O"))
    kwargs = {"json_body": None, "files": {"upload": ("sample", b"file")}}
    if async_mode:
        async with AsyncForgeClient("https://forge.test", transport=transport) as client:
            with pytest.raises(ValueError, match="json_body and files"):
                await client.request("POST", "items", **kwargs)
    else:
        with ForgeClient("https://forge.test", transport=transport) as client:
            with pytest.raises(ValueError, match="json_body and files"):
                client.request("POST", "items", **kwargs)


@pytest.mark.parametrize("async_mode", [False, True])
async def test_control_plane_omits_json_for_reads(async_mode):
    def capture(request):
        assert request.content == b""
        assert "Content-Type" not in request.headers and "Content-Length" not in request.headers
        return httpx.Response(200, json={})

    transport = httpx.MockTransport(capture)
    token = "jfe_session_" + "A" * 48
    if async_mode:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            client.set_session_token(token)
            await client.capabilities()
    else:
        with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            client.set_session_token(token)
            client.capabilities()
