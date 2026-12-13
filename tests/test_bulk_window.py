import asyncio
import threading

import pytest

import json_api_forge.enterprise as enterprise
from json_api_forge import AsyncForgeCluster, ForgeCluster, ForgeEndpoint

ENDPOINTS = [ForgeEndpoint("one", "https://one.test")]
LIMIT = 10_000
WIDTH = 4


def test_sync_submission_window_and_order(monkeypatch):
    release = threading.Event()
    submitted = 0

    class TrackingPool(enterprise.ThreadPoolExecutor):
        def submit(self, *args, **kwargs):
            nonlocal submitted
            submitted += 1
            return super().submit(*args, **kwargs)

    def request(*args, json_body, **kwargs):
        if json_body["id"] == 0:
            assert release.wait(5)
        if json_body["id"] == WIDTH:
            release.set()
        if json_body["id"] == 20:
            raise ValueError("row")
        return json_body["id"]

    monkeypatch.setattr(enterprise, "ThreadPoolExecutor", TrackingPool)
    with ForgeCluster(ENDPOINTS) as cluster:
        monkeypatch.setattr(cluster, "request", request)
        rows = cluster.bulk_create("p", "items", ({"id": i} for i in range(LIMIT)), max_workers=WIDTH)
    assert submitted <= WIDTH
    assert len(rows) == LIMIT
    for i, row in enumerate(rows):
        assert row.index == i
        if i == 20:
            assert isinstance(row.error, ValueError)
        else:
            assert row.value == i


@pytest.mark.asyncio
async def test_async_submission_window_and_order():
    release = asyncio.Event()
    peak = 0

    async def operation(i):
        nonlocal peak
        if i < WIDTH:
            peak = max(peak, len(asyncio.all_tasks() - baseline))
        if i == 0:
            await asyncio.wait_for(release.wait(), 5)
        if i == WIDTH:
            release.set()
        if i == 20:
            raise ValueError("row")
        return i

    async with AsyncForgeCluster(ENDPOINTS) as cluster:
        baseline = asyncio.all_tasks()
        rows = await cluster.bulk((lambda i=i: operation(i) for i in range(LIMIT)), concurrency=WIDTH)
    assert peak <= WIDTH + 1  # wait_for can create one extra task on older Python.
    assert len(rows) == LIMIT
    for i, row in enumerate(rows):
        assert row.index == i
        if i == 20:
            assert isinstance(row.error, ValueError)
        else:
            assert row.value == i


@pytest.mark.asyncio
async def test_cancelled_item_does_not_allow_next_mutation():
    calls = []

    async def cancel():
        calls.append("cancel")
        raise asyncio.CancelledError

    async def write():
        calls.append("write")

    async with AsyncForgeCluster(ENDPOINTS) as cluster:
        with pytest.raises(asyncio.CancelledError):
            await cluster.bulk([cancel, write], concurrency=1)
    assert calls == ["cancel"]
