from __future__ import annotations

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import create_async_engine
from starlette.requests import Request

from framework.config import ProjectConfig
from framework.security import authenticate_request, clear_api_key_auth_cache, create_api_key, init_security


@pytest.mark.asyncio
async def test_api_key_cache_isolated_across_reloaded_security_databases(tmp_path):
    first_url = f"sqlite+aiosqlite:///{tmp_path / 'first.db'}"
    second_url = f"sqlite+aiosqlite:///{tmp_path / 'second.db'}"

    def config(url):
        return ProjectConfig.model_validate(
            {
                "slug": "same-project",
                "name": "Same project",
                "databases": {"primary": {"url": url}},
                "security": {"api_key_cache_ttl_seconds": 60},
            }
        )

    first = create_async_engine(first_url)
    second = create_async_engine(second_url)
    try:
        await init_security(first)
        await init_security(second)
        made = await create_api_key(first, project_slug="same-project", name="original", roles=[], permissions=["old.read"])
        request = Request({"type": "http", "headers": [(b"x-api-key", made["api_key"].encode())], "query_string": b""})
        assert (await authenticate_request(request, config(first_url), first)).permissions == {"old.read"}
        # Simulate a new runtime generation with the same slug and empty security DB.
        with pytest.raises(HTTPException) as exc:
            await authenticate_request(request, config(second_url), second)
        assert exc.value.status_code == 401
        # The old generation may still drain in-flight work independently.
        assert (await authenticate_request(request, config(first_url), first)).permissions == {"old.read"}
    finally:
        clear_api_key_auth_cache("same-project")
        await first.dispose()
        await second.dispose()


@pytest.mark.asyncio
@pytest.mark.parametrize("ttl", [0, 2])
async def test_revocation_bound_includes_database_read_latency(tmp_path, monkeypatch, ttl):
    from collections import OrderedDict
    from types import SimpleNamespace

    from sqlalchemy import event

    import framework.security as security

    url = f"sqlite+aiosqlite:///{tmp_path / 'shared.db'}"
    project = ProjectConfig.model_validate(
        {
            "slug": "shared",
            "name": "Shared",
            "databases": {"primary": {"url": url}},
            "security": {"api_key_cache_ttl_seconds": ttl},
        }
    )
    writer, reader = create_async_engine(url), create_async_engine(url)
    now = 100.0
    monkeypatch.setattr(security, "time", SimpleNamespace(monotonic=lambda: now))
    writer_cache, reader_cache = OrderedDict(), OrderedDict()
    monkeypatch.setattr(security, "_api_key_auth_cache", writer_cache)
    try:
        await init_security(writer)
        made = await create_api_key(writer, project_slug="shared", name="key", roles=[], permissions=["notes.read"])
        request = Request({"type": "http", "headers": [(b"x-api-key", made["api_key"].encode())]})
        assert (await authenticate_request(request, project, writer)).key_id == made["id"]

        @event.listens_for(reader.sync_engine, "after_cursor_execute", once=True)
        def slow_read(*args):
            nonlocal now
            now += 1.5

        monkeypatch.setattr(security, "_api_key_auth_cache", reader_cache)
        assert (await authenticate_request(request, project, reader)).key_id == made["id"]
        monkeypatch.setattr(security, "_api_key_auth_cache", writer_cache)
        assert await security.revoke_api_key(writer, "shared", made["id"])
        with pytest.raises(HTTPException) as local:
            await authenticate_request(request, project, writer)
        assert local.value.status_code == 401

        monkeypatch.setattr(security, "_api_key_auth_cache", reader_cache)
        if ttl:
            assert reader_cache
            now = 100.0 + ttl
        with pytest.raises(HTTPException) as remote:
            await authenticate_request(request, project, reader)
        assert remote.value.status_code == 401
    finally:
        await reader.dispose()
        await writer.dispose()
