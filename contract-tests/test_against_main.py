from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI
from framework.editor_api import register_editor_api
from framework.editor_identity import init_editor_identity
from framework.settings import Settings
from sqlalchemy.ext.asyncio import create_async_engine

from json_api_forge import AsyncEditorControlPlaneClient, ForgeDocumentConflict, ForgeHTTPError

SETUP_TOKEN = "ForgeSetup_7wJ4fE9pQ2mR8yU6nC1xL5vA0sD3kH"


def _real_main_app(tmp_path: Path) -> FastAPI:
    apps = tmp_path / "app"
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

    settings = Settings(
        _env_file=None,
        app_env="development",
        editor_api_enabled=True,
        editor_token=SETUP_TOKEN,
        editor_require_https=False,
        editor_allowed_ips="",
        editor_trusted_hosts="localhost",
        editor_allow_create_projects=True,
        editor_allow_hooks=True,
        editor_allow_graphs=True,
        editor_attachment_dir=tmp_path / "attachments",
    )
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'internal.db'}")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await init_editor_identity(engine, mode="create")
        app.state.internal_engine = engine
        yield
        await engine.dispose()

    app = FastAPI(lifespan=lifespan)
    register_editor_api(app, apps_dir=apps, settings=settings)
    return app


def test_python_sdk_against_main_control_plane(tmp_path: Path) -> None:
    async def run() -> None:
        app = _real_main_app(tmp_path)
        transport = httpx.ASGITransport(app=app, client=("127.0.0.1", 43000))
        async with app.router.lifespan_context(app):
            async with AsyncEditorControlPlaneClient(
                "http://localhost",
                allow_insecure_http=True,
                transport=transport,
            ) as control:
                setup = await control.setup_founder(
                    SETUP_TOKEN,
                    "sdk-founder",
                    "Granite river orbits seven moons 42!",
                    "SDK Founder",
                )
                assert setup.data["profile"]["is_founder"] is True
                project, path = "Notes", "config/40-resources.json"
                async with AsyncEditorControlPlaneClient("http://localhost", allow_insecure_http=True, transport=transport) as peer:
                    await peer.login("sdk-founder", "Granite river orbits seven moons 42!")
                    base = (await control.document(project, path)).data["sha256"]
                    assert (await peer.document(project, path)).data["sha256"] == base
                    drafts = ['{ "resources": [] }\n', '{\n  "resources": []\n}\n']
                    writes = await asyncio.gather(
                        control.save_document(project, path, drafts[0], base),
                        peer.save_document(project, path, drafts[1], base),
                        return_exceptions=True,
                    )
                    conflicts = [i for i, result in enumerate(writes) if isinstance(result, ForgeDocumentConflict)]
                    assert len(conflicts) == 1
                    loser = conflicts[0]
                    winner = 1 - loser
                    fresh = (await control.document(project, path)).data
                    assert fresh["content"] == drafts[winner]
                    assert writes[winner].data["sha256"] == fresh["sha256"]
                    assert writes[loser].current_sha256 in (None, fresh["sha256"])
                    await peer.logout()
                capabilities = (await control.capabilities()).data
                assert "roles.manage" in capabilities["permission_catalog"]
                assert capabilities["call_client_revision"] == 2
                try:
                    own = (await control.sessions()).data["sessions"]
                except ForgeHTTPError as exc:
                    assert exc.status_code == 404 and control.has_session
                    own = None
                else:
                    assert len(own) == 1 and own[0]["current"]
                if "membership_revision" in (await control.members()).data["members"][0]:
                    assignment = {"role_id": "00000000-0000-0000-0000-000000000003", "project": "Notes"}
                    invite = await control.create_invitation([assignment])
                    async with AsyncEditorControlPlaneClient("http://localhost", allow_insecure_http=True, transport=transport) as worker:
                        await worker.register(invite.data["invitation"], "sdk.worker", "Copper falcon maps quiet valleys 84!", "Worker")
                        member = next(m for m in (await control.members()).data["members"] if m["username"] == "sdk.worker")
                        if own:
                            with pytest.raises(ForgeHTTPError) as denied:
                                await worker.sessions(user_id=own[0]["user_id"])
                            assert denied.value.status_code == 403 and worker.has_session
                            inventory = await control.sessions(user_id=member["id"], limit=1)
                            target = inventory.data["sessions"][0]
                            assert not target["current"]
                            assert (await control.revoke_session(target["id"], user_id=member["id"])).status_code == 204
                            with pytest.raises(ForgeHTTPError) as revoked:
                                await worker.sessions()
                            assert revoked.value.status_code == 401 and not worker.has_session and control.has_session
                            await worker.login("sdk.worker", "Copper falcon maps quiet valleys 84!")
                            assert (await control.revoke_all_sessions(user_id=member["id"])).status_code == 204
                            assert control.has_session
                            with pytest.raises(ForgeHTTPError) as revoked_all:
                                await worker.profile()
                            assert revoked_all.value.status_code == 401 and not worker.has_session
                            await worker.login("sdk.worker", "Copper falcon maps quiet valleys 84!")
                            assert (await worker.revoke_all_sessions()).status_code == 204
                            assert not worker.has_session
                            await worker.login("sdk.worker", "Copper falcon maps quiet valleys 84!")
                        revision = member["membership_revision"]
                        updated = await control.update_member(member["id"], [], expected_revision=revision)
                        assert updated.status_code == 204
                        with pytest.raises(ForgeHTTPError) as conflict:
                            await control.update_member(member["id"], [assignment], expected_revision=revision)
                        assert conflict.value.status_code == 409
                        if own:
                            await control.update_member(member["id"], [], active=False)
                            with pytest.raises(ForgeHTTPError) as disabled:
                                await worker.sessions()
                            assert disabled.value.status_code == 401 and not worker.has_session
                area = await control.create_area({"project": "Notes", "name": "SDK project area", "visibility": "open"})
                assert (await control.post_message(area.data["id"], "Control-plane integration is online")).status_code == 201
                room = area.data["id"]
                for n in range(4):
                    await control.post_message(room, f"History {n}")
                page = (await control.messages(room, limit=5)).data
                assert len(page["messages"]) == 5
                if "has_more" in page:
                    assert page["has_more"] is False and page["next_cursor"] is None
                    history = [row async for row in control.iter_messages(room, page_size=2)]
                    assert history == page["messages"][::-1]
                    with pytest.raises(ForgeHTTPError) as stale:
                        await control.messages(room, cursor="00000000-0000-4000-8000-000000000000")
                    assert stale.value.status_code == 410
                else:
                    with pytest.raises(ForgeHTTPError, match="cursor history"):
                        await anext(control.iter_messages(room, page_size=2))
                source = tmp_path / "Çağrı dosyası.txt"
                source.write_text("Unicode içerik: Azərbaycan — Türkiye", encoding="utf-8")
                uploaded = await control.upload_attachment(area.data["id"], source)
                metadata = (await control.attachments(area.data["id"])).data["attachments"][0]
                assert metadata["id"] == uploaded.data["id"]
                assert metadata["size"] == source.stat().st_size
                assert metadata["sha256"] == uploaded.data["sha256"]
                target = tmp_path / "real-download.txt"
                await control.download_attachment(
                    metadata["id"], target, expected_sha256=metadata["sha256"], expected_size=metadata["size"]
                )
                assert target.read_text(encoding="utf-8") == "Unicode içerik: Azərbaycan — Türkiye"
                call = await control.start_call(area.data["id"], mode="audio")
                ticket = await control.call_ticket(call.data["id"])
                url = control.call_client_url(ticket.data["call_client_path"], ticket.data["ticket"])
                assert "#ticket=" in url and "?ticket=" not in url
                await control.logout()
                assert not control.has_session

    asyncio.run(run())
