from __future__ import annotations

import asyncio

import pytest
from fastapi import HTTPException

from framework import protection
from framework.protection import ConcurrencyGate


@pytest.mark.asyncio
async def test_pending_budget_and_cancellation_release(monkeypatch):
    reasons = []
    monkeypatch.setattr(protection, "observe_concurrency_rejection", reasons.append)
    gate = ConcurrencyGate(1, 5, False, max_pending=2)
    await gate.__aenter__()
    first = asyncio.create_task(gate.__aenter__())
    second = asyncio.create_task(gate.__aenter__())
    try:
        await asyncio.sleep(0)
        assert gate.active == 1 and gate.pending == 2
        for _ in range(100):
            with pytest.raises(HTTPException) as error:
                await gate.__aenter__()
            assert error.value.status_code == 503
        assert reasons == ["queue_full"] * 100
        assert gate.pending == 2
        first.cancel()
        with pytest.raises(asyncio.CancelledError):
            await first
        assert gate.pending == 1
        await gate.__aexit__(None, None, None)
        await asyncio.wait_for(second, 1)
        assert gate.active == 1 and gate.pending == 0
        await gate.__aexit__(None, None, None)
        assert gate.active == 0
    finally:
        for task in (first, second):
            if not task.done():
                task.cancel()
        await asyncio.gather(first, second, return_exceptions=True)


@pytest.mark.asyncio
async def test_cancel_after_slot_is_granted_does_not_leak():
    gate = ConcurrencyGate(1, 5, False, max_pending=2)
    await gate.__aenter__()
    first = asyncio.create_task(gate.__aenter__())
    second = asyncio.create_task(gate.__aenter__())
    try:
        await asyncio.sleep(0)
        await gate.__aexit__(None, None, None)
        first.cancel()
        with pytest.raises(asyncio.CancelledError):
            await first
        await asyncio.wait_for(second, 1)
        assert gate.active == 1 and gate.pending == 0
        await gate.__aexit__(None, None, None)
        assert gate.active == 0
    finally:
        for task in (first, second):
            if not task.done():
                task.cancel()
        await asyncio.gather(first, second, return_exceptions=True)


@pytest.mark.asyncio
async def test_timeout_and_default_budget(monkeypatch):
    reasons = []
    monkeypatch.setattr(protection, "observe_concurrency_rejection", reasons.append)
    gate = ConcurrencyGate(1, 0.01, False)
    assert gate.max_pending == 1
    async with gate:
        with pytest.raises(HTTPException):
            await gate.__aenter__()
        assert gate.pending == 0 and gate.active == 1
    assert gate.active == 0 and reasons == ["queue_timeout"]
