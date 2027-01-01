import httpx
import pytest

from json_api_forge import AsyncEditorControlPlaneClient, EditorControlPlaneClient, ForgeHTTPError, ForgeSessionError

OLD = "jfe_session_" + "A" * 48
NEW = "jfe_session_" + "B" * 48
VALID = {"access_token": NEW, "token_type": "Bearer", "expires_in": 900, "profile": {"username": "worker"}}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "operation,args",
    [
        ("login", ("worker", "password")),
        ("register", ("jfi_" + "S" * 48, "worker", "password", "Worker")),
        ("setup_founder", ("S" * 32, "worker", "password", "Worker")),
    ],
)
@pytest.mark.parametrize("async_mode", [False, True])
async def test_session_changes_only_on_valid_authentication(operation, args, async_mode):
    payload = None
    expected = OLD
    status = 200

    def handler(request):
        if request.url.path.endswith("/me"):
            assert request.headers["Authorization"] == f"Bearer {expected}"
            return httpx.Response(200, json={})
        assert "Authorization" not in request.headers
        return httpx.Response(status, json=payload)

    cls = AsyncEditorControlPlaneClient if async_mode else EditorControlPlaneClient
    client = cls("https://forge.test", transport=httpx.MockTransport(handler))

    async def run(method, *arguments):
        result = getattr(client, method)(*arguments)
        return await result if async_mode else result

    try:
        client.set_session_token(OLD)
        for invalid in [
            [],
            {},
            *({k: v for k, v in VALID.items() if k != field} for field in VALID),
            *(dict(VALID, access_token=value) for value in [None, 123, NEW + " ", "bad", "é" + NEW]),
            dict(VALID, token_type="Basic"),
            dict(VALID, expires_in=True),
            dict(VALID, expires_in=0),
            dict(VALID, profile=[]),
            dict(VALID, profile={}),
        ]:
            payload = invalid
            with pytest.raises(ForgeSessionError) as failure:
                await run(operation, *args)
            assert NEW not in repr(failure.value)
            assert OLD not in repr(failure.value)
            await run("profile")
        status, payload = 401, {"detail": "denied"}
        with pytest.raises(ForgeHTTPError) as denied:
            await run(operation, *args)
        assert not isinstance(denied.value, ForgeSessionError)
        await run("profile")
        status, payload = 200, VALID
        response = await run(operation, *args)
        assert NEW not in repr(response)
        assert response.data["profile"] == VALID["profile"]
        expected = NEW
        await run("profile")
    finally:
        await run("aclose" if async_mode else "close")
