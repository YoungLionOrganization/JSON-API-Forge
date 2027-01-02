from __future__ import annotations

import hashlib
import json
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Column, Integer, MetaData, String, Table, insert
from sqlalchemy.ext.asyncio import create_async_engine
from starlette.websockets import WebSocketDisconnect

from framework.editor_api import EditorControlPlane, register_editor_api
from framework.editor_call_client import parse_ice_servers
from framework.editor_database import browse_rows, database_catalog
from framework.editor_identity import EditorAccess, EditorPrincipal, _role_within_authority, init_editor_identity
from framework.settings import Settings

SETUP_TOKEN = "ForgeSetup_7wJ4fE9pQ2mR8yU6nC1xL5vA0sD3kH"


def _project(apps: Path) -> Path:
    project = apps / "Notes"
    (project / "config").mkdir(parents=True)
    (project / "hooks").mkdir()
    (project / "graphs").mkdir()
    (project / "app.json").write_text(
        json.dumps(
            {
                "slug": "notes",
                "name": "Notes",
                "databases": {"primary": {"url": "sqlite+aiosqlite:///./data/notes.db"}},
                "resources": [],
            }
        ),
        encoding="utf-8",
    )
    (project / "config" / "40-resources.json").write_text('{"resources": []}\n', encoding="utf-8")
    (project / "hooks" / "private.py").write_text("def run():\n    return True\n", encoding="utf-8")
    return project


def _settings(tmp_path: Path, **overrides) -> Settings:
    values = dict(
        _env_file=None,
        editor_api_enabled=True,
        editor_token=SETUP_TOKEN,
        editor_require_https=False,
        editor_allowed_ips="",
        editor_trusted_hosts="testserver,localhost",
        editor_allow_create_projects=True,
        editor_allow_hooks=True,
        editor_allow_graphs=True,
        editor_attachment_dir=tmp_path / "attachments",
        editor_login_max_attempts=3,
        editor_login_lock_seconds=60,
        editor_call_ice_servers_json=('[{"urls":"turns:turn.example.test:5349","username":"worker","credential":"TURN_TEST_SECRET"}]'),
    )
    values.update(overrides)
    return Settings(**values)


def _account_app(tmp_path: Path, *, restored: bool = False) -> tuple[FastAPI, Settings]:
    apps = tmp_path / "app"
    if not restored:
        _project(apps)
    settings = _settings(tmp_path)
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'internal.db'}")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await init_editor_identity(engine, mode="validate" if restored else "create")
        app.state.internal_engine = engine
        yield
        await engine.dispose()

    app = FastAPI(lifespan=lifespan)
    register_editor_api(app, apps_dir=apps, settings=settings)
    return app, settings


def _founder(client: TestClient) -> str:
    response = client.post(
        "/__forge/editor/v1/setup/founder",
        headers={"X-Forge-Setup-Token": SETUP_TOKEN},
        json={"username": "founder", "password": "Granite river orbits seven moons 42!", "display_name": "Forge Founder"},
    )
    assert response.status_code == 201, response.text
    return response.json()["access_token"]


def test_call_ice_server_configuration_is_bounded() -> None:
    assert (
        parse_ice_servers('[{"urls":"turns:turn.example.test:5349","username":"worker","credential":"secret"}]')[0]["username"] == "worker"
    )
    with pytest.raises(RuntimeError):
        parse_ice_servers('[{"urls":"https://example.test/credential-leak"}]')
    with pytest.raises(RuntimeError):
        parse_ice_servers("[]")


def test_account_bootstrap_roles_invitations_and_project_scopes(tmp_path: Path) -> None:
    app, _ = _account_app(tmp_path)
    with TestClient(app) as client:
        assert client.get("/__forge/editor/v1/setup/status").json()["initialized"] is False
        founder_token = _founder(client)
        founder_headers = {"Authorization": f"Bearer {founder_token}"}
        assert client.get("/__forge/editor/v1/setup/status").json()["initialized"] is True
        assert (
            client.post(
                "/__forge/editor/v1/setup/founder",
                headers={"X-Forge-Setup-Token": SETUP_TOKEN},
                json={"username": "other", "password": "Another difficult password 42!", "display_name": "Other"},
            ).status_code
            == 409
        )

        capabilities = client.get("/__forge/editor/v1/capabilities", headers=founder_headers).json()
        assert capabilities["api_version"] == 2
        assert capabilities["database_browser"] and capabilities["collaboration"] and capabilities["calls"]
        assert capabilities["cross_process_locking"] is True
        assert "roles.manage" in capabilities["permission_catalog"]

        invitation = client.post(
            "/__forge/editor/v1/invitations",
            headers=founder_headers,
            json={
                "memberships": [{"role_id": "00000000-0000-0000-0000-000000000003", "project": "Notes"}],
                "expires_hours": 24,
            },
        )
        assert invitation.status_code == 201
        worker = client.post(
            "/__forge/editor/v1/auth/register",
            json={
                "invitation": invitation.json()["invitation"],
                "username": "worker.one",
                "password": "Copper falcon maps quiet valleys 84!",
                "display_name": "Worker One",
            },
        )
        assert worker.status_code == 201, worker.text
        worker_headers = {"Authorization": f"Bearer {worker.json()['access_token']}"}
        bootstrap = client.get("/__forge/editor/v1/capabilities", headers=worker_headers)
        assert bootstrap.status_code == 200
        assert bootstrap.json()["permissions"] == []
        assert bootstrap.json()["read_only"] is True
        scoped = client.get("/__forge/editor/v1/capabilities?project=Notes", headers=worker_headers)
        assert scoped.status_code == 200
        assert scoped.json()["collaboration"] and "messages.write" in scoped.json()["permissions"]
        assert "roles.read" not in scoped.json()["permissions"]
        assert scoped.json()["allow_create_projects"] is False
        assert client.get("/__forge/editor/v1/capabilities?project=Other", headers=worker_headers).status_code == 403
        assert client.get("/__forge/editor/v1/me?project=Notes", headers=worker_headers).json()["username"] == "worker.one"
        assert client.get("/__forge/editor/v1/me?project=Other", headers=worker_headers).status_code == 403
        assert (
            client.patch("/__forge/editor/v1/me?project=Notes", headers=worker_headers, json={"status": "Ready"}).json()["status"]
            == "Ready"
        )
        assert client.get("/__forge/editor/v1/roles", headers=worker_headers).status_code == 403
        assert [item["directory"] for item in client.get("/__forge/editor/v1/projects", headers=worker_headers).json()["projects"]] == [
            "Notes"
        ]

        documents = client.get("/__forge/editor/v1/projects/Notes/documents", headers=worker_headers).json()["documents"]
        assert {item["path"] for item in documents} == {"app.json", "config/40-resources.json"}
        current = (tmp_path / "app/Notes/config/40-resources.json").read_bytes()
        saved = client.put(
            "/__forge/editor/v1/projects/Notes/documents/config/40-resources.json",
            headers=worker_headers,
            json={"content": '{\n  "resources": []\n}\n', "expected_sha256": hashlib.sha256(current).hexdigest()},
        )
        assert saved.status_code == 200
        assert (
            client.put(
                "/__forge/editor/v1/projects/Notes/documents/hooks/private.py",
                headers=worker_headers,
                json={"content": "print('unsafe')\n", "expected_sha256": "new"},
            ).status_code
            == 403
        )
        members = client.get("/__forge/editor/v1/members", headers=founder_headers).json()["members"]
        assert {member["username"] for member in members} == {"founder", "worker.one"}


def test_login_throttle_profile_collaboration_files_and_calls(tmp_path: Path) -> None:
    app, settings = _account_app(tmp_path)
    with TestClient(app) as client:
        token = _founder(client)
        headers = {"Authorization": f"Bearer {token}"}
        for _ in range(settings.editor_login_max_attempts):
            response = client.post("/__forge/editor/v1/auth/login", json={"username": "founder", "password": "wrong password"})
            assert response.status_code == 401
        locked = client.post(
            "/__forge/editor/v1/auth/login",
            json={"username": "founder", "password": "Granite river orbits seven moons 42!"},
        )
        assert locked.status_code == 429 and int(locked.headers["Retry-After"]) > 0

        profile = client.patch(
            "/__forge/editor/v1/me",
            headers=headers,
            json={"title": "Platform founder", "bio": "Maintains the Forge control plane.", "timezone": "Asia/Baku"},
        )
        assert profile.status_code == 200 and profile.json()["timezone"] == "Asia/Baku"

        area = client.post(
            "/__forge/editor/v1/areas",
            headers=headers,
            json={"project": "Notes", "name": "General project area", "visibility": "open"},
        )
        assert area.status_code == 201
        area_id = area.json()["id"]
        message = client.post(
            f"/__forge/editor/v1/areas/{area_id}/messages",
            headers=headers,
            json={"body": "The migration window starts at 21:00.", "kind": "announcement"},
        )
        assert message.status_code == 201
        assert client.get(f"/__forge/editor/v1/areas/{area_id}/messages", headers=headers).json()["messages"][0]["kind"] == "announcement"

        note = client.post(
            "/__forge/editor/v1/notes",
            headers=headers,
            json={"project": "Notes", "area_id": area_id, "title": "Migration checklist", "body": "Back up, validate, deploy."},
        )
        assert note.status_code == 201
        assert client.get("/__forge/editor/v1/notes?project=Notes", headers=headers).json()["notes"][0]["revision"] == 1

        uploaded = client.post(
            f"/__forge/editor/v1/areas/{area_id}/attachments",
            headers=headers,
            files={"upload": ("plan.txt", b"signed migration plan", "text/plain")},
        )
        assert uploaded.status_code == 201, uploaded.text
        attachment_id = uploaded.json()["id"]
        attachments = client.get(f"/__forge/editor/v1/areas/{area_id}/attachments", headers=headers)
        assert attachments.status_code == 200
        listed = attachments.json()["attachments"]
        assert listed[0]["id"] == attachment_id
        assert listed[0]["original_name"] == "plan.txt"
        assert "stored_name" not in listed[0]
        downloaded = client.get(f"/__forge/editor/v1/attachments/{attachment_id}", headers=headers)
        assert downloaded.content == b"signed migration plan"
        assert "attachment" in downloaded.headers["content-disposition"].lower()

        call = client.post("/__forge/editor/v1/calls", headers=headers, json={"area_id": area_id, "mode": "video"})
        assert call.status_code == 201
        call_id = call.json()["id"]
        listed_calls = client.get(f"/__forge/editor/v1/areas/{area_id}/calls", headers=headers)
        assert listed_calls.status_code == 200
        assert listed_calls.json()["calls"][0]["id"] == call_id
        assert listed_calls.json()["calls"][0]["participants"] == 0
        ticket = client.post(f"/__forge/editor/v1/calls/{call_id}/ticket", headers=headers).json()["ticket"]
        page = client.get(f"/__forge/editor/v1/call-client/{call_id}")
        assert page.status_code == 200
        assert ticket not in page.text
        assert "TURN_TEST_SECRET" not in page.text
        assert "script-src 'nonce-" in page.headers["content-security-policy"]
        assert "camera=(self)" in page.headers["permissions-policy"]
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect(f"/__forge/editor/v1/ws/calls/{call_id}?ticket={ticket}") as socket:
                socket.receive_json()
        with client.websocket_connect(f"/__forge/editor/v1/ws/calls/{call_id}", subprotocols=["forge-call-v1", ticket]) as socket:
            assert socket.accepted_subprotocol == "forge-call-v1"
            hello = socket.receive_json()
            assert hello["type"] == "peers" and hello["peers"] == []
            assert hello["mode"] == "video"
            assert client.get(f"/__forge/editor/v1/areas/{area_id}/calls", headers=headers).json()["calls"][0]["participants"] == 1
            assert hello["ice_servers"][0]["credential"] == "TURN_TEST_SECRET"
            socket.send_json({"type": "heartbeat"})
            socket.send_json({"type": "hangup"})
            with pytest.raises(WebSocketDisconnect):
                socket.receive_json()
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect(f"/__forge/editor/v1/ws/calls/{call_id}", subprotocols=["forge-call-v1", ticket]) as socket:
                socket.receive_json()


@pytest.mark.asyncio
async def test_database_browser_is_read_only_and_respects_hidden_fields(tmp_path: Path) -> None:
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'project.db'}")
    metadata = MetaData()
    table = Table(
        "customers",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(80)),
        Column("secret", String(80)),
    )
    async with engine.begin() as connection:
        await connection.run_sync(metadata.create_all)
        await connection.execute(insert(table).values(id=1, name="Ada", secret="not-for-editor"))
    resource = SimpleNamespace(
        enabled=True,
        database="primary",
        table="customers",
        path="customers",
        readable_fields=None,
        hidden_fields=["secret"],
        primary_key="id",
    )
    runtime = SimpleNamespace(
        config=SimpleNamespace(slug="crm", resources=[resource]),
        registry=SimpleNamespace(engines={"primary": engine}, tables={("primary", "customers"): table}),
    )
    principal = EditorPrincipal("u1", "founder", "Founder", True, None)
    access = EditorAccess(principal, frozenset({"*"}), frozenset(), frozenset({"Founder"}), 1000, ("*",), (), ("*",))
    catalog = database_catalog(runtime, access, expose_undeclared=False)
    assert catalog["raw_sql"] is False
    assert catalog["databases"][0]["tables"][0]["columns"][2]["readable"] is False
    rows = await browse_rows(runtime, access, alias="primary", table_name="customers", limit=10, offset=0, expose_undeclared=False)
    assert rows["rows"] == [{"id": 1, "name": "Ada"}]
    assert rows["read_only"] is True
    await engine.dispose()


def test_editor_rejects_symlinked_control_documents(tmp_path: Path) -> None:
    apps = tmp_path / "app"
    project = _project(apps)
    outside = tmp_path / "outside.json"
    outside.write_text('{"secret": true}', encoding="utf-8")
    (project / "config" / "90-secret.json").symlink_to(outside)
    control = EditorControlPlane(apps, _settings(tmp_path))
    with pytest.raises(Exception, match="symlinked"):
        control.list_documents("Notes")


def test_editor_can_start_after_setup_secret_is_removed(tmp_path: Path) -> None:
    app = FastAPI()
    register_editor_api(
        app,
        apps_dir=tmp_path,
        settings=_settings(
            tmp_path,
            editor_token="",
            editor_setup_enabled=False,
            editor_legacy_token_enabled=False,
        ),
    )
    assert "/__forge/editor/v1/auth/login" in app.openapi()["paths"]


def test_delegated_role_scope_cannot_escape_with_glob_characters() -> None:
    principal = EditorPrincipal("worker", "worker", "Worker", False, None)
    caller = EditorAccess(
        principal,
        frozenset({"projects.read", "documents.read", "databases.rows.read"}),
        frozenset({"manager"}),
        frozenset({"Manager"}),
        500,
        ("config/?",),
        (),
        ("primary:?",),
    )
    literal_child = {
        "id": "literal",
        "rank": 100,
        "permissions": ["projects.read"],
        "document_allow": ["config/a"],
        "document_deny": [],
        "database_allow": ["primary:x"],
    }
    wildcard_child = {
        **literal_child,
        "id": "wildcard",
        "document_allow": ["config/*"],
        "database_allow": ["primary:*"],
    }
    assert _role_within_authority(literal_child, caller)
    assert not _role_within_authority(wildcard_child, caller)

    denied_caller = EditorAccess(
        principal,
        caller.permissions,
        caller.role_ids,
        caller.role_names,
        caller.rank,
        ("config/*",),
        ("config/secret.json",),
        caller.database_allow,
    )
    role_without_inherited_deny = {**literal_child, "document_allow": ["config/a"]}
    assert not _role_within_authority(role_without_inherited_deny, denied_caller)
    role_with_inherited_deny = {
        **role_without_inherited_deny,
        "document_deny": ["config/secret.json"],
    }
    assert _role_within_authority(role_with_inherited_deny, denied_caller)


def test_invalid_invitation_is_rejected_before_password_hashing(tmp_path: Path, monkeypatch) -> None:
    app, _ = _account_app(tmp_path)

    def must_not_run(_password: str) -> str:
        raise AssertionError("password KDF ran for an invalid invitation")

    monkeypatch.setattr("framework.editor_identity._password_digest", must_not_run)
    with TestClient(app) as client:
        response = client.post(
            "/__forge/editor/v1/auth/register",
            json={
                "invitation": "jfi_" + "!" * 40,
                "username": "worker.two",
                "password": "Copper falcon maps quiet valleys 84!",
                "display_name": "Worker Two",
            },
        )
    assert response.status_code == 401


def test_role_mutation_revokes_pending_invitation(tmp_path: Path) -> None:
    app, _ = _account_app(tmp_path)
    with TestClient(app) as client:
        founder_headers = {"Authorization": f"Bearer {_founder(client)}"}
        role_payload = {
            "name": "Release Helper",
            "rank": 300,
            "permissions": ["projects.read", "documents.read"],
            "document_allow": ["app.json"],
            "document_deny": [],
            "database_allow": [],
        }
        role = client.post("/__forge/editor/v1/roles", headers=founder_headers, json=role_payload)
        assert role.status_code == 201, role.text
        role_id = role.json()["id"]
        invitation = client.post(
            "/__forge/editor/v1/invitations",
            headers=founder_headers,
            json={"memberships": [{"role_id": role_id, "project": "Notes"}]},
        )
        assert invitation.status_code == 201
        role_payload["permissions"] = ["projects.read"]
        assert client.put(f"/__forge/editor/v1/roles/{role_id}", headers=founder_headers, json=role_payload).status_code == 200
        rejected = client.post(
            "/__forge/editor/v1/auth/register",
            json={
                "invitation": invitation.json()["invitation"],
                "username": "worker.three",
                "password": "Copper falcon maps quiet valleys 84!",
                "display_name": "Worker Three",
            },
        )
        assert rejected.status_code == 401


def test_history_cursor_pages_identical_timestamps_and_is_scoped_to_room(tmp_path, monkeypatch):
    from datetime import datetime, timezone

    from framework import editor_identity

    app, _ = _account_app(tmp_path)
    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {_founder(client)}"}

        def room(name):
            response = client.post(
                "/__forge/editor/v1/areas", headers=headers, json={"project": "Notes", "name": name, "visibility": "open"}
            )
            assert response.status_code == 201
            return f"/__forge/editor/v1/areas/{response.json()['id']}/messages"

        path = room("General")
        other = room("Announcements")
        stamp = datetime.now(timezone.utc)
        monkeypatch.setattr(editor_identity, "_now", lambda: stamp)
        ids = []
        for i in range(13):
            message = client.post(path, headers=headers, json={"body": f"Message {i}"})
            assert message.status_code == 201
            ids.append(message.json()["id"])

        params = {"limit": 3}
        seen = []
        for index in range(5):
            page = client.get(path, headers=headers, params=params).json()
            batch = [message["id"] for message in page["messages"]]
            assert batch == sorted(batch)
            seen = batch + seen
            assert page["has_more"] is (index < 4)
            assert page["next_cursor"] == (batch[0] if index < 4 else None)
            params["cursor"] = page["next_cursor"]
        assert seen == sorted(ids)

        before = stamp.isoformat()
        assert client.get(path, headers=headers, params={"before": before}).json()["messages"] == []
        assert client.get(other, headers=headers, params={"cursor": ids[0]}).status_code == 410
        assert client.get(path, headers=headers, params={"cursor": "invalid"}).status_code == 422
        assert client.get(path, headers=headers, params={"cursor": ids[0], "before": before}).status_code == 422
        assert client.get(path, params={"cursor": ids[0]}).status_code == 401


def _register_worker(client, headers):
    invitation = client.post(
        "/__forge/editor/v1/invitations",
        headers=headers,
        json={"memberships": [{"role_id": "00000000-0000-0000-0000-000000000003", "project": "Notes"}]},
    )
    assert invitation.status_code == 201
    response = client.post(
        "/__forge/editor/v1/auth/register",
        json={
            "invitation": invitation.json()["invitation"],
            "username": "worker.one",
            "password": "Copper falcon maps quiet valleys 84!",
            "display_name": "Worker One",
        },
    )
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_concurrent_member_edits_cannot_disable_or_reassign_founder(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    app, _ = _account_app(tmp_path)
    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {_founder(client)}"}
        path = "/__forge/editor/v1/members"

        def founder():
            members = client.get(path, headers=headers).json()["members"]
            (owner,) = [m for m in members if m["is_founder"]]
            return owner

        original = founder()
        gate = Barrier(2)

        def edit(payload):
            gate.wait(timeout=5)
            return client.put(f"{path}/{original['id']}", headers=headers, json=payload).status_code

        disable = {"active": False, "memberships": [], "expected_revision": original["membership_revision"]}
        reassign = {"memberships": [{"role_id": "00000000-0000-0000-0000-000000000003", "project": "Notes"}]}
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert list(pool.map(edit, [disable, reassign])) == [403, 403]
        current = founder()
        assert current["active"] and current["id"] == original["id"]
        assert current["membership_revision"] == original["membership_revision"]
        assert current["memberships"] == original["memberships"]


def test_concurrent_membership_edits_reject_stale_snapshot(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    app, _ = _account_app(tmp_path)
    with TestClient(app) as client:
        headers = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, headers)
        path = "/__forge/editor/v1/members"

        def member():
            return next(m for m in client.get(path, headers=headers).json()["members"] if m["username"] == "worker.one")

        original = member()
        revision = original["membership_revision"]
        assert len(revision) == 64 and revision == member()["membership_revision"]
        target = f"{path}/{original['id']}"
        gate = Barrier(2)

        def change(project):
            payload = {
                "memberships": [{"role_id": original["memberships"][0]["role_id"], "project": project}],
                "expected_revision": revision,
            }
            gate.wait(timeout=5)
            return client.put(target, headers=headers, json=payload).status_code, project

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = sorted(pool.map(change, ["First", "Second"]))
        assert [r[0] for r in results] == [204, 409]
        current = member()
        assert [m["project"] for m in current["memberships"]] == [results[0][1]]
        assert current["membership_revision"] != revision
        stale = {"memberships": [], "active": False, "expected_revision": revision}
        assert client.put(target, headers=headers, json=stale).status_code == 409
        assert client.get("/__forge/editor/v1/capabilities", headers=worker).status_code == 200
        assert client.put(target, headers=headers, json={**stale, "expected_revision": "bad"}).status_code == 422
        assert client.put(target, headers=headers, json={"memberships": [], "active": False}).status_code == 204
        assert client.get("/__forge/editor/v1/capabilities", headers=worker).status_code == 401


def test_session_inventory_selective_revocation_and_account_isolation(tmp_path):
    app, _ = _account_app(tmp_path)
    path = "/__forge/editor/v1/auth/sessions"
    with TestClient(app) as client:
        first = _founder(client)
        owner = {"Authorization": f"Bearer {first}"}
        worker = _register_worker(client, owner)
        second = client.post(
            "/__forge/editor/v1/auth/login", json={"username": "founder", "password": "Granite river orbits seven moons 42!"}
        ).json()["access_token"]
        alternate = {"Authorization": f"Bearer {second}"}
        inventory = client.get(path, headers=owner)
        assert inventory.status_code == 200
        assert inventory.headers["cache-control"] == "no-store"
        assert client.get(path).status_code == 401
        for token in (first, second):
            assert token not in inventory.text and hashlib.sha256(token.encode()).hexdigest() not in inventory.text
        sessions = inventory.json()["sessions"]
        assert len(sessions) == 2
        current, other = sorted(sessions, key=lambda s: not s["current"])
        assert current["current"] and not other["current"]
        assert "user_agent_hash" not in inventory.text
        assert client.get(path, headers=owner, params={"limit": 1}).json()["has_more"]
        assert client.get(path, headers=owner, params={"limit": 0}).status_code == 422
        assert client.get(path, headers=worker, params={"user_id": current["user_id"]}).status_code == 403
        target = f"{path}/{other['id']}"
        assert client.delete(target, headers=worker).status_code == 404
        assert client.get(path, headers=alternate).status_code == 200
        assert client.delete(target, headers=owner).status_code == 204
        assert client.get(path, headers=alternate).status_code == 401
        assert client.delete(target, headers=owner).status_code == 404
        assert client.get(path, headers=owner).json()["sessions"] == [current]
        own = client.get(path, headers=worker).json()["sessions"][0]
        scope = {"user_id": own["user_id"]}
        listed = client.get(path, headers=owner, params=scope).json()["sessions"]
        assert listed[0]["id"] == own["id"] and not listed[0]["current"]
        assert client.delete(f"{path}/{own['id']}", headers=owner, params=scope).status_code == 204
        assert client.get(path, headers=worker).status_code == 401
        events = client.get("/__forge/editor/v1/audit", headers=owner).json()["events"]
        revocations = [e for e in events if e["action"] == "session.revoke"]
        assert sorted(e["target"] for e in revocations) == sorted([current["user_id"], own["user_id"]])
        assert other["id"] not in str(revocations)
        assert client.delete(f"{path}/{current['id']}", headers=owner).status_code == 204
        assert client.get(path, headers=owner).status_code == 401


def test_quiesced_sqlite_restore_preserves_data_files_and_access(tmp_path):
    import shutil
    import sqlite3
    from contextlib import closing

    live, backup, restored = (tmp_path / name for name in ("live", "backup", "restored"))
    app, _ = _account_app(live)
    api = "/__forge/editor/v1"
    payload = b"approved business record"
    with TestClient(app) as client:
        owner = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, owner)
        permissions = client.get(f"{api}/capabilities?project=Notes", headers=worker).json()["permissions"]
        area = client.post(f"{api}/areas", headers=owner, json={"project": "Notes", "name": "Recovery", "visibility": "open"}).json()["id"]
        upload = client.post(f"{api}/areas/{area}/attachments", headers=owner, files={"upload": ("record.txt", payload, "text/plain")})
        assert upload.status_code == 201
        attachment = upload.json()["id"]

    (live / "data").mkdir()
    with closing(sqlite3.connect(live / "data/notes.db")) as db:
        db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, attachment TEXT)")
        db.execute("INSERT INTO notes VALUES (1, ?)", (attachment,))
        db.commit()

    def digests(root):
        return {p.relative_to(root): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}

    expected = {folder: digests(live / folder) for folder in ("app", "attachments")}
    for source, target in ((live, backup), (backup, restored)):
        (target / "data").mkdir(parents=True)
        for relative in ("internal.db", "data/notes.db"):
            with closing(sqlite3.connect(source / relative)) as origin, closing(sqlite3.connect(target / relative)) as replica:
                origin.backup(replica)
                assert replica.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                assert replica.execute("PRAGMA foreign_key_check").fetchall() == []
        for folder, expected_files in expected.items():
            shutil.copytree(source / folder, target / folder)
            assert digests(target / folder) == expected_files

    live.rename(tmp_path / "offline")
    with closing(sqlite3.connect(restored / "data/notes.db")) as db:
        assert db.execute("SELECT * FROM notes").fetchall() == [(1, attachment)]
    recovered, _ = _account_app(restored, restored=True)
    with TestClient(recovered) as client:
        login = client.post(f"{api}/auth/login", json={"username": "worker.one", "password": "Copper falcon maps quiet valleys 84!"})
        fresh = {"Authorization": f"Bearer {login.json()['access_token']}"}
        assert client.get(f"{api}/capabilities?project=Notes", headers=fresh).json()["permissions"] == permissions
        assert client.get(f"{api}/capabilities?project=Other", headers=fresh).status_code == 403
        download = client.get(f"{api}/attachments/{attachment}", headers=fresh)
        assert download.status_code == 200
        assert hashlib.sha256(download.content).digest() == hashlib.sha256(payload).digest()


def test_revoke_all_sessions_is_scoped_and_audited(tmp_path):
    app, _ = _account_app(tmp_path)
    sessions = "/__forge/editor/v1/auth/sessions"
    revoke = f"{sessions}/revoke-all"
    with TestClient(app) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, founder)
        login = client.post(
            "/__forge/editor/v1/auth/login", json={"username": "worker.one", "password": "Copper falcon maps quiet valleys 84!"}
        )
        other = {"Authorization": f"Bearer {login.json()['access_token']}"}
        active = client.get(sessions, headers=worker).json()["sessions"]
        assert len(active) == 2
        worker_id = active[0]["user_id"]
        founder_id = client.get(sessions, headers=founder).json()["sessions"][0]["user_id"]

        assert client.post(revoke).status_code == 401
        assert client.post(revoke, headers=worker, params={"user_id": founder_id}).status_code == 403
        assert client.get(sessions, headers=founder).status_code == 200
        assert client.post(revoke, headers=founder, params={"user_id": worker_id}).status_code == 204
        for credentials in (worker, other):
            assert client.get(sessions, headers=credentials).status_code == 401
        assert client.post(revoke, headers=founder, params={"user_id": worker_id}).status_code == 404
        events = client.get("/__forge/editor/v1/audit", headers=founder).json()["events"]
        revocations = [event for event in events if event["action"] == "session.revoke_all"]
        assert [event["target"] for event in revocations] == [worker_id]
        assert all(session["id"] not in str(revocations) for session in active)
        assert client.post(revoke, headers=founder).status_code == 204
        assert client.get(sessions, headers=founder).status_code == 401


@pytest.mark.parametrize("change", [{"active": False}, {"password_hash": "replaced"}])
def test_login_rechecks_account_before_issuing_session(tmp_path, monkeypatch, change):
    from sqlalchemy import update

    from framework.editor_identity import EditorIdentityStore, editor_users

    app, _ = _account_app(tmp_path)
    new_session = EditorIdentityStore._new_session

    async def change_before_insert(store, principal, *args, **kwargs):
        async with store.engine.begin() as conn:
            await conn.execute(update(editor_users).where(editor_users.c.id == principal.user_id).values(**change))
        return await new_session(store, principal, *args, **kwargs)

    with TestClient(app) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        _register_worker(client, founder)
        monkeypatch.setattr(EditorIdentityStore, "_new_session", change_before_insert)
        response = client.post(
            "/__forge/editor/v1/auth/login", json={"username": "worker.one", "password": "Copper falcon maps quiet valleys 84!"}
        )
        assert response.status_code == 401
        assert "access_token" not in response.json()


def test_member_recovery_is_founder_only_single_use_and_audited(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    app, _ = _account_app(tmp_path)
    root = "/__forge/editor/v1"
    redeem = f"{root}/auth/recovery/complete"
    sessions = f"{root}/auth/sessions"
    old = {"username": "worker.one", "password": "Copper falcon maps quiet valleys 84!"}
    with TestClient(app) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, founder)
        other = {"Authorization": "Bearer " + client.post(f"{root}/auth/login", json=old).json()["access_token"]}
        worker_id = client.get(sessions, headers=worker).json()["sessions"][0]["user_id"]
        founder_id = client.get(sessions, headers=founder).json()["sessions"][0]["user_id"]
        issue = f"{root}/members/{worker_id}/password-recovery"
        assert client.post(issue).status_code == 401
        assert client.post(issue, headers=worker).status_code == 403
        assert client.post(f"{root}/members/{founder_id}/password-recovery", headers=founder).status_code == 403
        issued = client.post(issue, headers=founder)
        assert issued.status_code == 201 and issued.headers["cache-control"] == "no-store"
        assert issued.json()["expires_in"] == 900
        token = issued.json()["recovery_token"]
        password = "Silver ridge evening meadow 731!"
        body = {"recovery_token": token, "new_password": password}
        assert client.get(sessions, headers={"Authorization": "Bearer " + token}).status_code == 401
        for invalid in ({"recovery_token": token}, {**body, "new_password": "short"}, {**body, "unused": password}):
            result = client.post(redeem, json=invalid)
            assert result.status_code == 422 and token not in result.text and password not in result.text
        gate = Barrier(2)

        def consume(_):
            gate.wait(timeout=5)
            return client.post(redeem, json=body).status_code

        with ThreadPoolExecutor(max_workers=2) as workers:
            assert sorted(workers.map(consume, range(2))) == [204, 401]
        assert client.post(redeem, json=body).status_code == 401
        for credentials in (worker, other):
            assert client.get(sessions, headers=credentials).status_code == 401
        assert client.post(f"{root}/auth/login", json=old).status_code == 401
        assert client.post(f"{root}/auth/login", json={**old, "password": password}).status_code == 200
        audit = client.get(f"{root}/audit", headers=founder)
        assert token not in audit.text and password not in audit.text
        events = [e for e in audit.json()["events"] if e["action"].startswith("password_recovery.")]
        assert sorted((e["action"], e["actor_id"], e["target"]) for e in events) == [
            ("password_recovery.complete", worker_id, worker_id),
            ("password_recovery.issue", founder_id, worker_id),
        ]


def test_recovery_expires_and_is_invalidated_by_rotation_or_disable(tmp_path, monkeypatch):
    from datetime import timedelta

    from framework import editor_identity

    now = editor_identity._now()
    monkeypatch.setattr(editor_identity, "_now", lambda: now)
    app, _ = _account_app(tmp_path)
    root = "/__forge/editor/v1"
    with TestClient(app) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, founder)
        user_id = client.get(f"{root}/auth/sessions", headers=worker).json()["sessions"][0]["user_id"]
        member = f"{root}/members/{user_id}"
        issue = f"{member}/password-recovery"

        def issue_code():
            return client.post(issue, headers=founder).json()["recovery_token"]

        def rejected(token):
            body = {"recovery_token": token, "new_password": "Silver ridge evening meadow 731!"}
            response = client.post(f"{root}/auth/recovery/complete", json=body)
            assert response.status_code == 401
            return response.json()

        first = issue_code()
        second = issue_code()
        rotated = rejected(first)
        now += timedelta(minutes=15)
        assert rejected(second) == rotated
        third = issue_code()
        assert client.put(member, headers=founder, json={"memberships": [], "active": False}).status_code == 204
        assert client.post(issue, headers=founder).status_code == 404
        assert client.put(member, headers=founder, json={"memberships": [], "active": True}).status_code == 204
        assert rejected(third) == rotated


def test_recovery_rolls_back_on_audit_failure_and_limits_input(tmp_path, monkeypatch):
    from framework.editor_identity import EditorIdentityStore

    app, _ = _account_app(tmp_path)
    root = "/__forge/editor/v1"
    path = f"{root}/auth/recovery/complete"
    with TestClient(app, raise_server_exceptions=False) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, founder)
        user_id = client.get(f"{root}/auth/sessions", headers=worker).json()["sessions"][0]["user_id"]
        issued = client.post(f"{root}/members/{user_id}/password-recovery", headers=founder)
        body = {"recovery_token": issued.json()["recovery_token"], "new_password": "Silver ridge evening meadow 731!"}
        assert client.post(path, json={**body, "new_password": "x" * 8192}).status_code == 413
        broken = json.dumps({**body, "new_password": body["new_password"] + chr(0xD800)})
        assert client.post(path, content=broken, headers={"Content-Type": "application/json"}).status_code == 422

        def unavailable(*args):
            raise RuntimeError("audit unavailable")

        with monkeypatch.context() as patch:
            patch.setattr(EditorIdentityStore, "_account_audit", unavailable)
            assert client.post(path, json=body).status_code == 500
        assert client.get(f"{root}/auth/sessions", headers=worker).status_code == 200
        old = {"username": "worker.one", "password": "Copper falcon maps quiet valleys 84!"}
        assert client.post(f"{root}/auth/login", json=old).status_code == 200
        assert client.post(path, json=body).status_code == 204


def test_document_conflict_metadata_is_opt_in_and_read_scoped(tmp_path, monkeypatch):
    app, _ = _account_app(tmp_path)
    path = "/__forge/editor/v1/projects/Notes/documents/config/40-resources.json"
    with TestClient(app) as client:
        founder = {"Authorization": f"Bearer {_founder(client)}"}
        worker = _register_worker(client, founder)
        current = client.get(path, headers=founder).json()
        assert current == client.get(path, headers=worker).json()
        body = {"expected_sha256": current["sha256"], "content": '{\n  "resources": []\n}\n'}
        saved = client.put(path, headers=founder, json=body)
        assert saved.status_code == 200
        legacy = client.put(path, headers=worker, json=body)
        assert legacy.status_code == 409 and isinstance(legacy.json()["detail"], str)
        worker["X-Forge-Conflict-Format"] = "revision-v1"
        conflict = client.put(path, headers=worker, json=body)
        assert conflict.status_code == 409
        assert conflict.json()["detail"] == {"code": "document_revision_conflict", "current_sha256": saved.json()["sha256"]}
        assert conflict.headers["cache-control"] == "no-store"
        original = EditorAccess.permits
        with monkeypatch.context() as patch:
            patch.setattr(EditorAccess, "permits", lambda self, permission: permission != "documents.read" and original(self, permission))
            denied = client.put(path, headers=worker, json=body)
            assert denied.status_code == 409 and denied.json()["detail"] == {"code": "document_revision_conflict"}
        assert client.get(path, headers=founder).json()["sha256"] == saved.json()["sha256"]
        (tmp_path / "app/Notes/config/40-resources.json").unlink()
        missing = client.put(path, headers=worker, json=body)
        assert missing.status_code == 409 and missing.json()["detail"] == {"code": "document_revision_conflict"}
