from __future__ import annotations

import asyncio

import pytest

from framework import db
from framework.config import ProjectConfig


def project():
    return ProjectConfig.model_validate(
        {
            "slug": "rollback",
            "name": "Rollback",
            "databases": {
                "primary": {"url": "sqlite+aiosqlite:///:memory:"},
                "archive": {"url": "sqlite+aiosqlite:///:memory:"},
            },
            "resources": [{"path": "items", "table": "items"}],
        }
    )


@pytest.mark.asyncio
async def test_registry_cancellation_drains_all_engines_even_after_second_cancel(monkeypatch):
    created = []
    entered = asyncio.Event()
    disposing = asyncio.Event()
    release = asyncio.Event()

    class Engine:
        disposed = False

        async def dispose(self):
            disposing.set()
            await release.wait()
            self.disposed = True

    def create(*args, **kwargs):
        engine = Engine()
        created.append(engine)
        return engine

    async def reflect(*args):
        entered.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(db, "create_async_engine", create)
    monkeypatch.setattr(db, "_reflect_table", reflect)
    task = asyncio.create_task(db.build_registry(project()))
    try:
        await asyncio.wait_for(entered.wait(), 1)
        task.cancel()
        await asyncio.wait_for(disposing.wait(), 1)
        task.cancel()
        await asyncio.sleep(0)
        assert not task.done()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(task, 1)
        assert len(created) == 2 and all(engine.disposed for engine in created)
    finally:
        release.set()
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)


@pytest.mark.asyncio
async def test_registry_rollback_bounds_slow_engine_and_preserves_setup_error(monkeypatch):
    created = []

    class Engine:
        disposed = False

        async def dispose(self):
            if self is created[0]:
                await asyncio.Event().wait()
            self.disposed = True

    def create(*args, **kwargs):
        engine = Engine()
        created.append(engine)
        return engine

    async def reflect(*args):
        raise RuntimeError("original setup failure")

    monkeypatch.setattr(db, "create_async_engine", create)
    monkeypatch.setattr(db, "_reflect_table", reflect)
    monkeypatch.setattr(db, "_ROLLBACK_DISPOSE_TIMEOUT", 0.01)
    with pytest.raises(RuntimeError, match="original setup failure"):
        await asyncio.wait_for(db.build_registry(project()), 1)
    assert len(created) == 2
    assert created[1].disposed
