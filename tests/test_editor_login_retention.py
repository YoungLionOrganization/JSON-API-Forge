from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from prometheus_client import REGISTRY
from sqlalchemy import func, insert, select
from sqlalchemy.ext.asyncio import create_async_engine

from framework import editor_identity
from framework.editor_identity import EditorIdentityStore, editor_login_attempts, init_editor_identity
from framework.settings import Settings


def attempts(outcome):
    return REGISTRY.get_sample_value("json_api_forge_editor_login_total", {"outcome": outcome}) or 0


@pytest.mark.asyncio
async def test_expired_attempts_drain_in_batches_without_removing_live_locks(tmp_path, monkeypatch):
    now = datetime(2027, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(editor_identity, "_now", lambda: now)
    settings = Settings(_env_file=None, editor_login_max_attempts=3, editor_login_window_seconds=60, editor_login_lock_seconds=300)
    url = f"sqlite+aiosqlite:///{tmp_path / 'login.db'}"
    first, second = create_async_engine(url), create_async_engine(url)
    writer, reader = EditorIdentityStore(first, settings), EditorIdentityStore(second, settings)
    table = editor_login_attempts
    lock = writer._attempt_key("worker", "127.0.0.1")

    async def count():
        async with second.connect() as conn:
            return await conn.scalar(select(func.count()).select_from(table))

    try:
        await init_editor_identity(first)
        async with first.begin() as conn:
            await conn.execute(
                insert(table), [{"attempt_key": f"{index:064x}", "failures": 1, "window_started_at": now} for index in range(300)]
            )
        before = {kind: attempts(kind) for kind in ("failed", "blocked", "expired")}
        for store in (writer, reader, writer):
            await store._record_login_failure(lock)
        assert await count() == 301
        now += timedelta(seconds=60)
        await reader._record_login_failure("current")
        assert await count() == 302
        now += timedelta(seconds=1)
        for expected in (175, 48, 5):
            await writer._record_login_failure(f"new-{expected}")
            assert await count() == expected
        with pytest.raises(HTTPException) as error:
            await reader._assert_login_available(lock)
        assert error.value.status_code == 429 and error.value.headers["Retry-After"] == "239"
        assert attempts("failed") - before["failed"] == 7
        assert attempts("expired") - before["expired"] == 300
        assert attempts("blocked") - before["blocked"] == 1
        now += timedelta(seconds=239)
        await reader._assert_login_available(lock)
        await reader._record_login_failure("after-expiry")
        assert await count() == 1
    finally:
        await first.dispose()
        await second.dispose()


@pytest.mark.asyncio
async def test_concurrent_workers_record_one_shared_lockout(tmp_path, monkeypatch):
    import asyncio

    now = datetime(2027, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(editor_identity, "_now", lambda: now)
    settings = Settings(_env_file=None, editor_login_max_attempts=3, editor_login_window_seconds=60, editor_login_lock_seconds=300)
    url = f"sqlite+aiosqlite:///{tmp_path / 'shared.db'}"
    first, second = create_async_engine(url), create_async_engine(url)
    writer, peer = EditorIdentityStore(first, settings), EditorIdentityStore(second, settings)
    try:
        await init_editor_identity(first)
        key = writer._attempt_key("one", "127.0.0.1")
        results = await asyncio.gather(
            *(store._record_login_failure(key) for store in (writer, peer, writer, peer)), return_exceptions=True
        )
        assert results == [None] * 4
        for store in (writer, peer):
            with pytest.raises(HTTPException) as error:
                await store._assert_login_available(key)
            assert error.value.status_code == 429

        now += timedelta(seconds=61)
        await peer._record_login_failure(key)
        with pytest.raises(HTTPException) as locked:
            await writer._assert_login_available(key)
        assert locked.value.headers["Retry-After"] == "239"
        now += timedelta(seconds=239)
        await peer._record_login_failure(key)
        await writer._assert_login_available(key)
        async with first.connect() as conn:
            assert await conn.scalar(select(editor_login_attempts.c.failures)) == 1
    finally:
        await first.dispose()
        await second.dispose()
