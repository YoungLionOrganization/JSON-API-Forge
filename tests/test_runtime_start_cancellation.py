from __future__ import annotations

import asyncio

import pytest

from framework import runtime
from framework.config import ForgeConfig, ProjectConfig


def project(slug):
    return ProjectConfig.model_validate({"slug": slug, "name": slug, "databases": {"primary": {"url": "sqlite+aiosqlite:///:memory:"}}})


@pytest.mark.parametrize("boundary", ["sql", "mongo"])
@pytest.mark.asyncio
async def test_start_cancellation_releases_only_owned_resources(monkeypatch, boundary):
    services = []
    reached = asyncio.Event()
    cleaning = asyncio.Event()
    release = asyncio.Event()

    class Service:
        closed = 0

        async def close(self):
            cleaning.set()
            await release.wait()
            self.closed += 1

        dispose = close

    def service(*args, **kwargs):
        result = Service()
        services.append(result)
        return result

    async def sql(cfg):
        if cfg.slug == "second" and boundary == "sql":
            reached.set()
            await asyncio.Event().wait()
        return service()

    async def mongo(cfg):
        if cfg.slug == "second" and boundary == "mongo":
            reached.set()
            await asyncio.Event().wait()
        return service()

    monkeypatch.setattr(runtime, "build_registry", sql)
    monkeypatch.setattr(runtime, "build_mongo_registry", mongo)
    monkeypatch.setattr(runtime, "MemoryRateLimiter", service)
    monkeypatch.setattr(runtime, "build_cache", service)
    monkeypatch.setattr(runtime, "DataSourceManager", service)
    monkeypatch.setattr(runtime, "build_event_hub", service)
    first = project("first")
    owner = runtime.RuntimeManager(ForgeConfig(projects=[first]))
    await owner.start()
    borrowed = owner.runtimes["first"]
    owned = project("owned")
    manager = runtime.RuntimeManager(ForgeConfig(projects=[first, owned, project("second")]), reuse=owner.runtimes)
    task = asyncio.create_task(manager.start())
    try:
        await asyncio.wait_for(reached.wait(), 1)
        task.cancel()
        await asyncio.wait_for(cleaning.wait(), 1)
        task.cancel()
        await asyncio.sleep(0)
        assert not task.done()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(task, 1)
        assert borrowed.available and borrowed._leases == 1
        assert all(item.closed == 0 for item in services[:6])
        assert all(item.closed == 1 for item in services[6:])
        assert not manager.runtimes["owned"].available
        assert not manager.runtimes["second"].available
        await manager.close()
        assert all(item.closed == 1 for item in services[6:])
    finally:
        release.set()
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        await manager.close()
        await owner.close()
    assert all(item.closed == 1 for item in services)


@pytest.mark.asyncio
async def test_service_cancelled_during_close_does_not_skip_remaining_services():
    closed = []

    class CancelledService:
        async def close(self):
            closed.append("cancelled")
            raise asyncio.CancelledError

    class RemainingService:
        async def dispose(self):
            closed.append("remaining")

    manager = runtime.RuntimeManager(ForgeConfig(projects=[project("one")]))
    entry = manager.runtimes["one"]
    entry.event_hub = CancelledService()
    entry.registry = RemainingService()
    with pytest.raises(RuntimeError, match="cleanup completed"):
        await manager.close()
    assert closed == ["cancelled", "remaining"]
    await manager.close()
    assert closed == ["cancelled", "remaining"]


@pytest.mark.asyncio
async def test_start_rollback_times_out_stalled_dispose_and_preserves_cancellation(monkeypatch):
    closed = []

    class Registry:
        async def dispose(self):
            try:
                await asyncio.Event().wait()
            finally:
                closed.append("sql")

    async def sql(cfg):
        return Registry()

    cancellation = asyncio.CancelledError("startup")

    async def mongo(cfg):
        raise cancellation

    monkeypatch.setattr(runtime, "build_registry", sql)
    monkeypatch.setattr(runtime, "build_mongo_registry", mongo)
    monkeypatch.setattr(runtime, "_SERVICE_CLOSE_TIMEOUT", 0.01)
    manager = runtime.RuntimeManager(ForgeConfig(projects=[project("one")]))

    # Python 3.10 loses the cancellation message across a Task boundary.
    async def check_start():
        with pytest.raises(asyncio.CancelledError, match="startup") as raised:
            await manager.start()
        assert raised.value is cancellation

    await asyncio.wait_for(check_start(), 1)
    assert closed == ["sql"]
    assert manager.runtimes["one"].registry is None
    await manager.close()
    assert closed == ["sql"]


@pytest.mark.parametrize("cleanup_error", [OSError, asyncio.CancelledError])
@pytest.mark.asyncio
async def test_second_backend_failure_survives_cleanup_error(monkeypatch, cleanup_error):
    disposed = []
    failure = ConnectionError("second backend unavailable")

    class Registry:
        async def dispose(self):
            disposed.append("sql")
            raise cleanup_error("dispose failed")

    async def sql(cfg):
        return Registry()

    async def mongo(cfg):
        raise failure

    monkeypatch.setattr(runtime, "build_registry", sql)
    monkeypatch.setattr(runtime, "build_mongo_registry", mongo)
    manager = runtime.RuntimeManager(ForgeConfig(projects=[project("one")]))
    entry = manager.runtimes["one"]
    with pytest.raises(ConnectionError) as raised:
        await manager._start_runtime(entry)
    assert raised.value is failure
    assert not entry.available and entry.registry is None
    assert disposed == ["sql"]
    await manager.close()
    assert disposed == ["sql"]
