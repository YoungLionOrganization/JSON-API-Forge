import asyncio
from types import SimpleNamespace

import pymongo
import pytest

from framework import mongo


def project():
    databases = {
        name: SimpleNamespace(uri=name, database="test", max_pool_size=2, min_pool_size=0, server_selection_timeout_ms=100)
        for name in ("first", "second")
    }
    return SimpleNamespace(mongo_databases=databases)


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [RuntimeError, asyncio.CancelledError])
async def test_partial_mongo_registry_drains_clients_and_preserves_failure(monkeypatch, failure):
    closed = []

    class Client:
        def __init__(self, uri, **kwargs):
            self.name = uri

        def __getitem__(self, name):
            if self.name == "second":
                raise failure("database selection")
            return object()

        async def close(self):
            closed.append(self.name)
            if self.name == "first":
                raise asyncio.CancelledError("driver")

    monkeypatch.setattr(pymongo, "AsyncMongoClient", Client)
    with pytest.raises(failure, match="database selection"):
        await mongo.build_mongo_registry(project())
    assert sorted(closed) == ["first", "second"]


@pytest.mark.asyncio
async def test_cancel_during_mongo_rollback_drains_both_clients(monkeypatch):
    closing = asyncio.Event()
    release = asyncio.Event()
    closed = []

    class Client:
        def __init__(self, uri, **kwargs):
            self.name = uri

        def __getitem__(self, name):
            if self.name == "second":
                raise RuntimeError("selection failed")
            return object()

        async def close(self):
            closing.set()
            await release.wait()
            closed.append(self.name)

    monkeypatch.setattr(pymongo, "AsyncMongoClient", Client)
    task = asyncio.create_task(mongo.build_mongo_registry(project()))
    await asyncio.wait_for(closing.wait(), 1)
    task.cancel()
    await asyncio.sleep(0)
    release.set()
    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(task, 1)
    assert sorted(closed) == ["first", "second"]
