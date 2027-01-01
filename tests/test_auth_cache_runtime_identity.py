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


def _reader_worker(channel, url, raw_key, ttl):
    """Exercise a separate interpreter with its own SQL connection and cache."""
    import asyncio

    async def run():
        project = ProjectConfig(
            slug="workers",
            name="Workers",
            databases={"primary": {"url": url}},
            security={"api_key_cache_ttl_seconds": ttl},
        )
        engine = create_async_engine(url)
        request = Request({"type": "http", "headers": [(b"x-api-key", raw_key.encode())]})
        try:
            principal = await authenticate_request(request, project, engine)
            channel.send(principal.key_id)
            if not channel.poll(20) or channel.recv() != "revoked":
                raise TimeoutError("Did not observe the writer commit")
            # A positive TTL may retain the prior check up to the documented bound.
            if ttl:
                await asyncio.sleep(ttl)
            try:
                await authenticate_request(request, project, engine)
            except HTTPException as exc:
                channel.send(exc.status_code)
            else:
                channel.send(200)
        finally:
            await engine.dispose()

    with channel:
        asyncio.run(run())


@pytest.mark.asyncio
@pytest.mark.parametrize("ttl", [0, 0.25])
async def test_revocation_across_worker_processes(tmp_path, ttl):
    from multiprocessing import get_context

    import framework.security as security

    url = f"sqlite+aiosqlite:///{tmp_path / 'workers.db'}"
    project = ProjectConfig(
        slug="workers",
        name="Workers",
        databases={"primary": {"url": url}},
        security={"api_key_cache_ttl_seconds": ttl},
    )
    writer = create_async_engine(url)
    try:
        await init_security(writer)
        made = await create_api_key(writer, project_slug="workers", name="fixture", roles=[], permissions=["notes.read"])
        request = Request({"type": "http", "headers": [(b"x-api-key", made["api_key"].encode())]})
        context = get_context("spawn")
        owner, peer = context.Pipe()
        with owner, peer:
            reader = context.Process(target=_reader_worker, args=(peer, url, made["api_key"], ttl))
            reader.start()
            peer.close()
            try:
                assert owner.poll(20) and owner.recv() == made["id"]
                assert (await authenticate_request(request, project, writer)).key_id == made["id"]
                assert await security.revoke_api_key(writer, "workers", made["id"])
                owner.send("revoked")
                with pytest.raises(HTTPException) as local:
                    await authenticate_request(request, project, writer)
                assert local.value.status_code == 401
                assert owner.poll(20) and owner.recv() == 401
            finally:
                owner.close()
                reader.join(timeout=10)
                if reader.is_alive():
                    reader.terminate()
                    reader.join(timeout=5)
            assert reader.exitcode == 0
    finally:
        clear_api_key_auth_cache("workers")
        await writer.dispose()
