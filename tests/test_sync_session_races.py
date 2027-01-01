from concurrent.futures import ThreadPoolExecutor
from threading import Event

import httpx
import pytest

from json_api_forge import EditorControlPlaneClient, ForgeSessionError, ForgeSessionExpired

OLD = "jfe_session_" + "A" * 48
NEW = "jfe_session_" + "B" * 48


@pytest.mark.parametrize("operation", ["profile", "logout", "login"])
def test_inflight_response_cannot_replace_or_clear_new_credentials(operation):
    started = Event()
    release = Event()

    def handler(request):
        if request.headers.get("Authorization") == f"Bearer {NEW}":
            return httpx.Response(200, json={"username": "new"})
        if operation == "login":
            assert "Authorization" not in request.headers
        else:
            assert request.headers["Authorization"] == f"Bearer {OLD}"
        started.set()
        assert release.wait(5)
        if operation == "login":
            return httpx.Response(
                200, json={"access_token": OLD, "token_type": "Bearer", "expires_in": 900, "profile": {"username": "old"}}
            )
        if operation == "logout":
            return httpx.Response(204)
        return httpx.Response(401, json={"detail": "expired"})

    with (
        EditorControlPlaneClient("https://forge.test", transport=httpx.MockTransport(handler)) as client,
        ThreadPoolExecutor(max_workers=2) as pool,
    ):
        client.set_session_token(OLD)
        args = ("old", "password") if operation == "login" else ()
        pending = pool.submit(getattr(client, operation), *args)
        try:
            assert started.wait(5)
            pool.submit(client.set_session_token, NEW).result(timeout=3)
        finally:
            release.set()
        if operation == "logout":
            assert pending.result().status_code == 204
        else:
            with pytest.raises(ForgeSessionError if operation == "login" else ForgeSessionExpired):
                pending.result()
        assert client.profile().data["username"] == "new"
