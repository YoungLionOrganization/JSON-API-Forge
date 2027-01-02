from __future__ import annotations

import asyncio
from contextlib import nullcontext
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from json_api_forge import (
    AsyncEditorControlPlaneClient,
    EditorControlPlaneClient,
    ForgeDocumentConflict,
    ForgeHTTPError,
    ForgeResponse,
    ForgeSessionError,
    ForgeSessionExpired,
)

SESSION = "jfe_session_9M2vK7pQ4xR8sT6wY3nC5aH1dL0uB7eF9qA2sD4gH6jK8mN"
INVITATION = "jfi_" + "A" * 48
CALL_TICKET = "jfc_4qZ7bK2wM9sF6xR3nV8cD1hJ5pL0tY7uA2eG9mN6"


def test_sync_control_plane_session_scopes_files_and_redirect_policy(tmp_path: Path) -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        path = request.url.path
        if path.endswith("/auth/login"):
            assert "authorization" not in request.headers
            return httpx.Response(
                200,
                json={"access_token": SESSION, "token_type": "Bearer", "expires_in": 900, "profile": {"username": "worker"}},
                headers={"Set-Cookie": "ambient=must-not-return; Path=/"},
            )
        if path.endswith("/me"):
            assert request.headers["Authorization"] == f"Bearer {SESSION}"
            assert "cookie" not in request.headers
            assert request.headers["Cache-Control"] == "no-store"
            return httpx.Response(200, json={"username": "worker", "display_name": "Worker"})
        if path.endswith("/invitations"):
            assert request.method == "POST"
            return httpx.Response(201, json={"invitation": INVITATION})
        if "/documents/" in path:
            return httpx.Response(200, json={"path": path})
        if path.endswith("/areas/area-1/attachments") and request.method == "POST":
            assert request.headers["content-type"].startswith("multipart/form-data; boundary=")
            assert b"signed plan" in request.content
            return httpx.Response(201, json={"id": "attachment-1", "original_name": "plan.txt"})
        if path.endswith("/areas/area-1/attachments"):
            return httpx.Response(200, json={"attachments": [{"id": "attachment-1"}]})
        if path.endswith("/attachments/attachment-1"):
            return httpx.Response(200, content=b"signed plan", headers={"Content-Type": "application/octet-stream"})
        if path.endswith("/calls/call-1/ticket"):
            return httpx.Response(
                200,
                json={
                    "ticket": CALL_TICKET,
                    "call_client_path": "/__forge/editor/v1/call-client/call-1",
                },
            )
        if path.endswith("/roles"):
            return httpx.Response(302, headers={"Location": "https://attacker.test/collect"})
        if path.endswith("/members"):
            return httpx.Response(401, json={"detail": "expired"})
        return httpx.Response(200, json={"path": path})

    source = tmp_path / "plan.txt"
    source.write_bytes(b"signed plan")
    target = tmp_path / "downloaded-plan.txt"
    with EditorControlPlaneClient("https://forge.test/admin", transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ForgeSessionError):
            client.profile()
        authenticated = client.login("worker", "correct horse battery staple")
        assert client.has_session
        assert "access_token" not in authenticated.data
        assert authenticated.data["profile"]["username"] == "worker"
        assert client.profile().data["display_name"] == "Worker"
        invitation = client.create_invitation([{"role_id": "developer", "project": "Project One"}])
        assert invitation.data["invitation"] == INVITATION

        document = client.document("Project One", "config/40-resources.json")
        assert document.data["path"].endswith("/projects/Project One/documents/config/40-resources.json")
        assert b"Project%20One" in seen[-1].url.raw_path

        uploaded = client.upload_attachment("area-1", source)
        assert uploaded.data["id"] == "attachment-1"
        assert client.attachments("area-1").data["attachments"][0]["id"] == "attachment-1"
        downloaded = client.download_attachment("attachment-1", target)
        assert downloaded.data == target
        assert target.read_bytes() == b"signed plan"

        ticket = client.call_ticket("call-1").data
        call_url = client.call_client_url(ticket["call_client_path"], ticket["ticket"])
        parsed = urlsplit(call_url)
        assert parsed.scheme == "https" and parsed.netloc == "forge.test"
        assert parsed.path == "/admin/__forge/editor/v1/call-client/call-1"
        assert parsed.query == ""
        assert parse_qs(parsed.fragment) == {"ticket": [CALL_TICKET]}
        with pytest.raises(ValueError, match="same-origin"):
            client.call_client_url("https://attacker.test/call", CALL_TICKET)
        with pytest.raises(ValueError, match="Forge call path"):
            client.call_client_url("/unrelated/call-client/call-1", CALL_TICKET)
        with pytest.raises(ValueError, match="Forge call path"):
            client.call_client_url("/__forge/editor/v1/call-client/call-1\n", CALL_TICKET)

        with pytest.raises(ForgeHTTPError, match="Redirects are disabled"):
            client.roles()
        assert client.has_session
        with pytest.raises(ForgeHTTPError) as unauthorized:
            client.members()
        assert unauthorized.value.status_code == 401
        assert not client.has_session

    assert not client.has_session
    assert sum(request.url.host == "attacker.test" for request in seen) == 0


def test_control_plane_rejects_unsafe_credentials_and_attachment_inputs(tmp_path: Path) -> None:
    client = EditorControlPlaneClient(
        "https://forge.test",
        max_attachment_bytes=1024,
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json={})),
    )
    with pytest.raises(ValueError, match="format"):
        client.set_session_token("not-a-session-token" * 3)
    with pytest.raises(ValueError, match="invitation"):
        client.register("bad-token" * 8, "worker", "long enough password", "Worker")
    source = tmp_path / "large.bin"
    source.write_bytes(b"x" * 1025)
    client.set_session_token(SESSION)
    with pytest.raises(ValueError, match="max_attachment_bytes"):
        client.upload_attachment("area-1", source)
    with pytest.raises(ValueError, match="format"):
        client.call_client_url("/__forge/editor/v1/call-client/call-1", "jfc_short")
    client.close()


def test_attachment_paths_reject_source_symlinks_and_replace_destination_symlink(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_bytes(b"trusted source")
    source_link = tmp_path / "source-link.txt"
    victim = tmp_path / "victim.txt"
    target_link = tmp_path / "download.txt"
    victim.write_bytes(b"do not overwrite")
    try:
        source_link.symlink_to(source)
        target_link.symlink_to(victim)
    except OSError:
        pytest.skip("this platform does not permit unprivileged symlink creation")

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, content=b"safe download")
        return httpx.Response(201, json={"id": "uploaded"})

    with EditorControlPlaneClient(
        "https://forge.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        client.set_session_token(SESSION)
        with pytest.raises(ValueError, match="non-symlink"):
            client.upload_attachment("area-1", source_link)
        saved = client.download_attachment("attachment-1", target_link)

    assert saved.data == target_link.resolve()
    assert not target_link.is_symlink()
    assert target_link.read_bytes() == b"safe download"
    assert victim.read_bytes() == b"do not overwrite"


def test_async_control_plane_uses_same_security_contract(tmp_path: Path) -> None:
    async def run() -> None:
        requests: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            if request.url.path.endswith("/auth/login"):
                return httpx.Response(
                    200, json={"access_token": SESSION, "token_type": "Bearer", "expires_in": 900, "profile": {"username": "async-worker"}}
                )
            if request.url.path.endswith("/areas/area-2/attachments"):
                assert b"async file" in request.content
                return httpx.Response(201, json={"id": "async-attachment"})
            if request.url.path.endswith("/attachments/async-attachment"):
                return httpx.Response(200, content=b"async file")
            return httpx.Response(201, json={"id": "message-1"})

        source = tmp_path / "async.txt"
        source.write_bytes(b"async file")
        target = tmp_path / "async-download.txt"
        async with AsyncEditorControlPlaneClient(
            "https://forge.test",
            transport=httpx.MockTransport(handler),
        ) as client:
            authenticated = await client.login("async-worker", "correct horse battery staple")
            assert "access_token" not in authenticated.data
            await client.post_message("area-2", "Hello from async")
            await client.upload_attachment("area-2", source)
            downloaded = await client.download_attachment("async-attachment", target)
            assert downloaded.data == target
            assert target.read_bytes() == b"async file"
            assert all(request.headers.get("Authorization") == f"Bearer {SESSION}" for request in requests[1:])
        assert not client.has_session

    asyncio.run(run())


def test_sync_control_plane_exposes_complete_v050_surface() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path.endswith(("/setup/founder", "/auth/register")):
            return httpx.Response(
                201, json={"access_token": SESSION, "token_type": "Bearer", "expires_in": 900, "profile": {"is_founder": True}}
            )
        if request.url.path.endswith("/auth/logout") or (request.method == "PUT" and "/members/" in request.url.path):
            return httpx.Response(204)
        return httpx.Response(200, json={"ok": True})

    with EditorControlPlaneClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
        assert client.setup_status().data["ok"]
        client.setup_founder("S" * 32, "founder", "long secure password", " Founder ")
        client.register(INVITATION, "worker", "another secure password", " Worker ")
        assert client.capabilities().data["ok"]
        assert client.update_profile({"display_name": "Worker"}).data["ok"]
        assert client.projects().data["ok"]
        assert client.create_project("Billing", "billing").data["ok"]
        assert client.documents("Billing").data["ok"]
        assert client.save_document("Billing", "config/40-resources.json", "{}", "a" * 64).data["ok"]
        assert client.validate_project("Billing").data["ok"]
        assert client.roles().data["ok"]
        assert client.create_role({"name": "Reviewer", "rank": 30}).data["ok"]
        assert client.update_role("role-1", {"rank": 31}).data["ok"]
        assert client.members().data["ok"]
        assert client.update_member("user-1", [{"role_id": "role-1", "project": "Billing"}], active=False).status_code == 204
        assert client.create_invitation([{"role_id": "role-1", "project": "Billing"}], expires_hours=2).data["ok"]
        assert client.areas("Billing").data["ok"]
        assert client.create_area({"name": "Private", "visibility": "restricted"}).data["ok"]
        assert client.messages("area-1", limit=12).data["ok"]
        assert client.post_message("area-1", "Release ready", announcement=True).data["ok"]
        assert client.notes("Billing").data["ok"]
        assert client.create_note({"project": "Billing", "body": "Review"}).data["ok"]
        assert client.database_catalog("Billing").data["ok"]
        assert client.database_rows("Billing", "primary", "invoices", limit=12, offset=4).data["ok"]
        assert client.start_call("area-1", mode="audio").data["ok"]
        assert client.call_ticket("call-1").data["ok"]
        assert client.audit(project="Billing", limit=11).data["ok"]
        client.logout()

    assert not client.has_session
    assert any(request.url.params.get("project") == "Billing" for request in requests)
    assert any(b'"kind":"announcement"' in request.content for request in requests)


def test_async_control_plane_exposes_complete_v050_surface() -> None:
    async def run() -> None:
        requests: list[httpx.Request] = []

        async def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            if request.url.path.endswith(("/setup/founder", "/auth/register")):
                return httpx.Response(
                    201, json={"access_token": SESSION, "token_type": "Bearer", "expires_in": 900, "profile": {"is_founder": True}}
                )
            if request.url.path.endswith("/auth/logout") or (request.method == "PUT" and "/members/" in request.url.path):
                return httpx.Response(204)
            return httpx.Response(200, json={"ok": True})

        async with AsyncEditorControlPlaneClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
            assert (await client.setup_status()).data["ok"]
            await client.setup_founder("S" * 32, "founder", "long secure password", "Founder")
            await client.register(INVITATION, "worker", "another secure password", "Worker")
            assert (await client.capabilities()).data["ok"]
            assert (await client.profile()).data["ok"]
            assert (await client.update_profile({"display_name": "Worker"})).data["ok"]
            assert (await client.projects()).data["ok"]
            assert (await client.create_project("Billing", "billing")).data["ok"]
            assert (await client.documents("Billing")).data["ok"]
            assert (await client.document("Billing", "app.json")).data["ok"]
            assert (await client.save_document("Billing", "app.json", "{}", "a" * 64)).data["ok"]
            assert (await client.validate_project("Billing")).data["ok"]
            assert (await client.roles()).data["ok"]
            assert (await client.create_role({"name": "Reviewer"})).data["ok"]
            assert (await client.update_role("role-1", {"rank": 31})).data["ok"]
            assert (await client.members()).data["ok"]
            assert (await client.update_member("user-1", [], active=False)).status_code == 204
            assert (await client.create_invitation([], expires_hours=2)).data["ok"]
            assert (await client.areas("Billing")).data["ok"]
            assert (await client.create_area({"name": "Open"})).data["ok"]
            assert (await client.messages("area-1", limit=12)).data["ok"]
            assert (await client.post_message("area-1", "Hello", announcement=True)).data["ok"]
            assert (await client.notes("Billing")).data["ok"]
            assert (await client.create_note({"body": "Review"})).data["ok"]
            assert (await client.database_catalog("Billing")).data["ok"]
            assert (await client.database_rows("Billing", "primary", "invoices", limit=12, offset=4)).data["ok"]
            assert (await client.attachments("area-1", limit=12)).data["ok"]
            assert (await client.start_call("area-1", mode="audio")).data["ok"]
            assert (await client.call_ticket("call-1")).data["ok"]
            assert (await client.audit(project="Billing", limit=11)).data["ok"]
            await client.logout()

        assert not client.has_session
        assert any(request.url.params.get("offset") == "4" for request in requests)

    asyncio.run(run())


def test_control_plane_rejects_invalid_payloads_and_response_shapes(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="max_attachment_bytes"):
        EditorControlPlaneClient("https://forge.test", max_attachment_bytes=1)

    client = EditorControlPlaneClient(
        "https://forge.test",
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=[])),
    )
    with pytest.raises(ValueError, match="username"):
        client.login("", "password")
    with pytest.raises(ValueError, match="password"):
        client.login("worker", "bad\0password")
    with pytest.raises(ValueError, match="display_name"):
        client.setup_founder("S" * 32, "worker", "password", "   ")
    with pytest.raises(ValueError, match="ASCII"):
        client.set_session_token("jfe_session_" + "é" * 40)
    with pytest.raises(ForgeHTTPError, match="non-object"):
        client.setup_status()
    client.set_session_token(SESSION)
    client.stream_attachment = lambda *_args, **_kwargs: nullcontext(ForgeResponse(data=iter([{}]), status_code=200, request_id=None))  # type: ignore[method-assign]
    with pytest.raises(ForgeHTTPError, match="not binary"):
        client.download_attachment("attachment-1", tmp_path / "target.txt")
    with pytest.raises(ValueError, match="unavailable"):
        client.upload_attachment("area-1", tmp_path / "missing.txt")
    with pytest.raises(ValueError, match="regular"):
        client.upload_attachment("area-1", tmp_path)
    client.close()


async def _history(handler, asynchronous, **kwargs):
    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            client.set_session_token(SESSION)
            return [row async for row in client.iter_messages("room", **kwargs)]
    with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
        client.set_session_token(SESSION)
        return list(client.iter_messages("room", **kwargs))


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("maximum", [3, 8])
async def test_message_history_uses_opaque_cursor_and_honors_remaining_limit(asynchronous, maximum):
    from datetime import datetime, timezone

    rows = [{"id": f"00000000-0000-4000-8000-{n:012d}", "body": str(n)} for n in range(5)]
    before = datetime(2026, 1, 1, tzinfo=timezone.utc)
    seen = []

    def handler(request):
        assert request.url.path == "/__forge/editor/v1/areas/room/messages"
        assert request.headers["authorization"] == f"Bearer {SESSION}"
        params = request.url.params
        if not seen:
            assert params["before"] == before.isoformat()
            assert "cursor" not in params
            end = len(rows)
        else:
            assert "before" not in params
            end = next(i for i, row in enumerate(rows) if row["id"] == params["cursor"])
        limit = int(params["limit"])
        seen.append(limit)
        start = max(0, end - limit)
        return httpx.Response(
            200, json={"messages": rows[start:end], "has_more": bool(start), "next_cursor": rows[start]["id"] if start else None}
        )

    assert await _history(handler, asynchronous, before=before, page_size=2, max_items=maximum) == rows[::-1][:maximum]
    assert seen == ([2, 1] if maximum == 3 else [2, 2, 2])


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "payload",
    [
        {"messages": []},
        {"messages": [], "has_more": True, "next_cursor": None},
        {"messages": [{"id": "bad"}], "has_more": False, "next_cursor": None},
        {"messages": [], "has_more": 0, "next_cursor": None},
        {"messages": [], "has_more": False, "next_cursor": "bad"},
    ],
)
async def test_message_history_rejects_legacy_or_invalid_pages(asynchronous, payload):
    with pytest.raises(ForgeHTTPError) as error:
        await _history(lambda _: httpx.Response(200, json=payload, headers={"X-Request-ID": "page"}), asynchronous)
    assert error.value.request_id == "page"


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_message_history_rejects_repeated_ids(asynchronous):
    identity = "00000000-0000-4000-8000-000000000001"

    def handler(_):
        return httpx.Response(200, json={"messages": [{"id": identity}], "has_more": True, "next_cursor": identity})

    with pytest.raises(ForgeHTTPError):
        await _history(handler, asynchronous, max_items=2)


@pytest.mark.parametrize("kwargs", [{"page_size": 201}, {"max_items": False}, {"cursor": "invalid"}, {"before": 42}, {"page_size": 0}])
async def test_invalid_message_options_fail_before_request(kwargs):
    with pytest.raises(ValueError):
        await _history(lambda _: pytest.fail("invalid options reached server"), False, **kwargs)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_message_cursor_resume_rejects_silent_legacy_fallback(asynchronous):
    cursor = "00000000-0000-4000-8000-000000000001"

    def handler(request):
        assert request.url.params["cursor"] == cursor
        return httpx.Response(200, json={"messages": []})

    with pytest.raises(ForgeHTTPError, match="continuation"):
        await _history(handler, asynchronous, cursor=cursor)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_message_history_detects_overlap_beyond_anchor(asynchronous):
    ids = [f"00000000-0000-4000-8000-{i:012d}" for i in range(3)]

    def handler(request):
        first = "cursor" not in request.url.params
        rows = [{"id": ids[1 if first else 0]}, {"id": ids[2]}]
        return httpx.Response(200, json={"messages": rows, "has_more": first, "next_cursor": ids[1] if first else None})

    with pytest.raises(ForgeHTTPError, match="Repeated message"):
        await _history(handler, asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_member_update_optional_revision_and_conflict(asynchronous):
    import json

    revision = "7b" * 32
    memberships = [{"role_id": "reader", "project": "Notes"}]
    calls = []

    def handler(request):
        assert request.method == "PUT" and request.url.path == "/__forge/editor/v1/members/worker"
        body = json.loads(request.content)
        calls.append(body)
        if "expected_revision" in body:
            return httpx.Response(409, json={"detail": "stale"}, headers={"X-Request-ID": "conflict"})
        return httpx.Response(204)

    transport = httpx.MockTransport(handler)

    async def exercise(client):
        client.set_session_token(SESSION)

        async def update(**kwargs):
            result = client.update_member("worker", memberships, active=False, **kwargs)
            return await result if asynchronous else result

        assert (await update()).status_code == 204
        with pytest.raises(ForgeHTTPError) as error:
            await update(expected_revision=revision)
        assert (error.value.status_code, error.value.request_id) == (409, "conflict")
        assert client.has_session
        for invalid in (False, 5, "", "a" * 63, "A" * 64, "a" * 64 + "\n"):
            with pytest.raises(ValueError, match="expected_revision"):
                await update(expected_revision=invalid)

    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)
    else:
        with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)

    original = {"memberships": memberships, "active": False}
    assert calls == [original, {**original, "expected_revision": revision}]


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("outcome", ["success", "rotate", "forbidden", "expired"])
async def test_session_inventory_and_selective_revocation(asynchronous, outcome):
    current = "20261002150232432766-" + "a" * 64
    other = "20261002140232432766-" + "b" * 64
    path = "/__forge/editor/v1/auth/sessions"
    calls = []

    def handler(request):
        calls.append(request.method)
        assert request.headers["Authorization"] == f"Bearer {SESSION}"
        assert request.headers["Cache-Control"] == "no-store"
        if request.method == "GET":
            assert request.url.path == path
            assert dict(request.url.params) == {"limit": "2", "offset": "0"}
            return httpx.Response(
                200, json={"sessions": [{"id": current, "current": True}, {"id": other, "current": False}], "has_more": False}
            )
        assert request.method == "DELETE"
        if request.url.path == f"{path}/{other}":
            assert dict(request.url.params) == {"user_id": "worker"}
            return httpx.Response(204)
        assert request.url.path == f"{path}/{current}"
        assert not request.url.params
        if outcome == "rotate":
            client.set_session_token("jfe_session_" + "B" * 48)
        if outcome in ("expired", "forbidden"):
            return httpx.Response(
                401 if outcome == "expired" else 403, json={"detail": "denied"}, headers={"X-Request-ID": "trace", "Retry-After": "3"}
            )
        return httpx.Response(204)

    async def invoke(method, *args, **kwargs):
        result = method(*args, **kwargs)
        return await result if asynchronous else result

    async def exercise():
        client.set_session_token(SESSION)
        page = await invoke(client.sessions, limit=2)
        assert page.data["sessions"][0]["id"] == current
        assert (await invoke(client.revoke_session, other, user_id="worker")).status_code == 204
        assert client.has_session
        if outcome in ("expired", "forbidden"):
            with pytest.raises(ForgeHTTPError) as error:
                await invoke(client.revoke_session, current)
            assert error.value.status_code == (401 if outcome == "expired" else 403)
            assert isinstance(error.value, ForgeSessionExpired) == (outcome == "expired")
            assert isinstance(error.value, ForgeSessionError) == (outcome == "expired")
            assert error.value.detail == "denied"
            assert error.value.request_id == "trace"
            assert error.value.retry_after == "3"
        else:
            assert (await invoke(client.revoke_session, current)).status_code == 204
        assert client.has_session == (outcome in ("rotate", "forbidden"))
        assert calls == ["GET", "DELETE", "DELETE"]

    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise()
    else:
        with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise()


def test_session_inventory_rejects_invalid_scope_limits_and_bearer_as_id():
    transport = httpx.MockTransport(lambda _: pytest.fail("invalid session query reached transport"))
    with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
        client.set_session_token(SESSION)
        for params in [
            {"limit": True},
            {"limit": 0},
            {"limit": 201},
            {"offset": -1},
            {"offset": 1_000_001},
            {"offset": False},
            {"user_id": ""},
            {"user_id": SESSION},
        ]:
            with pytest.raises(ValueError):
                client.sessions(**params)
        for value in ["", SESSION, "../session"]:
            with pytest.raises(ValueError):
                client.revoke_session(value)


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"sessions": [], "has_more": 1},
        {"sessions": [{"id": SESSION, "current": True}], "has_more": False},
        {"sessions": [{"id": "20261002150232432766-" + digit * 64, "current": True} for digit in "ab"], "has_more": False},
    ],
)
async def test_malformed_inventory_does_not_replace_session(data):
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json=data, headers={"X-Request-ID": "inventory"}))
    async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
        client.set_session_token(SESSION)
        with pytest.raises(ForgeHTTPError) as error:
            await client.sessions()
        assert error.value.request_id == "inventory"
        assert SESSION not in str(error.value)
        assert client.has_session


def test_delayed_session_page_cannot_mark_new_login_as_revoked():
    current = "20261002150232432766-" + "a" * 64

    def handler(request):
        if request.method == "GET":
            client.set_session_token("jfe_session_" + "B" * 48)
            return httpx.Response(200, json={"sessions": [{"id": current, "current": True}], "has_more": False})
        return httpx.Response(204)

    with EditorControlPlaneClient("https://forge.test", transport=httpx.MockTransport(handler)) as client:
        client.set_session_token(SESSION)
        client.sessions()
        client.revoke_session(current)
        assert client.has_session


@pytest.mark.parametrize("client_type", [EditorControlPlaneClient, AsyncEditorControlPlaneClient])
@pytest.mark.parametrize("value", [1024.5, "2048", True])
def test_attachment_budget_rejects_coercion(client_type, value):
    with pytest.raises(TypeError, match="max_attachment_bytes"):
        client_type("https://forge.test/admin", max_attachment_bytes=value)


def test_sync_large_attachment_budget_is_independent(tmp_path):
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"ok"))
    with EditorControlPlaneClient("https://forge.test/admin", max_attachment_bytes=512 * 1024**2, transport=transport) as client:
        client.set_session_token(SESSION)
        target = tmp_path / "download"
        client.download_attachment("one", target)
        assert target.read_bytes() == b"ok"


async def test_async_large_attachment_budget_is_independent(tmp_path):
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"ok"))
    async with AsyncEditorControlPlaneClient("https://forge.test/admin", max_attachment_bytes=512 * 1024**2, transport=transport) as client:
        client.set_session_token(SESSION)
        target = tmp_path / "download"
        await client.download_attachment("one", target)
        assert target.read_bytes() == b"ok"


@pytest.mark.parametrize("asynchronous", [True, False])
@pytest.mark.parametrize("outcome", ["self", "rotate", "other", "forbidden", "missing", "expired"])
async def test_revoke_all_sessions_clears_only_the_revoked_credentials(asynchronous, outcome):
    calls = []

    def handler(request):
        calls.append(request.method)
        assert request.url.path == "/__forge/editor/v1/auth/sessions/revoke-all"
        assert request.headers["Authorization"] == f"Bearer {SESSION}"
        assert request.content == b""
        assert dict(request.url.params) == ({"user_id": "worker"} if outcome in {"other", "forbidden"} else {})
        if outcome == "rotate":
            client.set_session_token("jfe_session_" + "B" * 48)
        code = {"expired": 401, "forbidden": 403, "missing": 404}.get(outcome)
        return httpx.Response(code, json={"detail": "unavailable"}) if code else httpx.Response(204)

    async def exercise():
        client.set_session_token(SESSION)

        async def send(user_id):
            result = client.revoke_all_sessions(user_id=user_id)
            return await result if asynchronous else result

        with pytest.raises(ValueError, match="account ID"):
            await send(SESSION)
        if outcome in {"expired", "forbidden", "missing"}:
            with pytest.raises(ForgeHTTPError) as exc:
                await send("worker" if outcome == "forbidden" else None)
            assert exc.value.status_code == {"expired": 401, "forbidden": 403, "missing": 404}[outcome]
        else:
            assert (await send("worker" if outcome == "other" else None)).status_code == 204
        assert calls == ["POST"]
        assert client.has_session == (outcome not in {"self", "expired"})

    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise()
    else:
        with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise()


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "detail, expected",
    [
        ({"code": "document_revision_conflict", "current_sha256": "c" * 64}, "c" * 64),
        ({"code": "document_revision_conflict"}, None),
        ({"code": "document_revision_conflict", "current_sha256": "sensitive-value"}, None),
        ("Document changed on the server; reload before saving", None),
        ("Document no longer exists; reload before saving", None),
        ("Project is locked", False),
    ],
)
async def test_document_save_conflict_is_scoped_and_never_replayed(asynchronous, detail, expected):
    requests = []

    def conflict(request):
        requests.append(request)
        return httpx.Response(409, json={"detail": detail}, headers={"X-Request-ID": "conflict"})

    args = {"transport": httpx.MockTransport(conflict)}
    params = ("Notes", "app.json", '{"draft":1}', "a" * 64)
    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", **args) as client:
            client.set_session_token(SESSION)
            with pytest.raises(ForgeHTTPError) as error:
                await client.save_document(*params)
            assert client.has_session
    else:
        with EditorControlPlaneClient("https://forge.test", **args) as client:
            client.set_session_token(SESSION)
            with pytest.raises(ForgeHTTPError) as error:
                client.save_document(*params)
            assert client.has_session
    assert [request.method for request in requests] == ["PUT"]
    assert requests[0].headers.get("X-Forge-Conflict-Format") == "revision-v1"
    assert (error.value.status_code, error.value.request_id) == (409, "conflict")
    if expected is False:
        assert type(error.value) is ForgeHTTPError
    else:
        assert isinstance(error.value, ForgeDocumentConflict)
        assert error.value.current_sha256 == expected
        assert "sensitive-value" not in str(error.value)
