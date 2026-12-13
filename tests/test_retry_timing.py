import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock, Mock

import httpx
import pytest

from json_api_forge import AsyncForgeClient, ForgeClient, RetryPolicy


def utc_clock():
    return datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    "header,expected",
    [
        ("Thu, 01 Jan 2026 12:00:03 GMT", 3),
        ("Thu, 01 Jan 2026 14:00:03 +0200", 3),
        ("Thu, 01 Jan 2026 11:59:59 GMT", 0),
        ("Thu, 01 Jan 2026 12:00:59 GMT", 5),
        ("Thursday, 01-Jan-26 12:00:03 GMT", 3),
        ("Thu Jan  1 12:00:03 2026", 3),
        ("Thu, 99 Jan 2026 12:00:03 GMT", 1),
        ("invalid", 1),
        ("NaN", 1),
        ("-5", 1),
        ("0.25", 0.25),
        ("120", 5),
    ],
)
def test_retry_after_uses_utc_and_never_exceeds_cap(header, expected):
    policy = RetryPolicy(backoff_seconds=1, max_backoff_seconds=5, jitter_ratio=0, utc_clock=utc_clock)
    assert policy.delay(1, retry_after=header) == expected


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_retry_after_reaches_client_sleep(monkeypatch, asynchronous):
    attempts = []

    def handle(request):
        attempts.append(request.headers["X-Request-ID"])
        return httpx.Response(429 if len(attempts) == 1 else 200, headers={"Retry-After": "Thu, 01 Jan 2026 12:00:03 GMT"}, json={})

    options = dict(transport=httpx.MockTransport(handle), retry_policy=RetryPolicy(max_backoff_seconds=5, utc_clock=utc_clock))
    if asynchronous:
        sleep = AsyncMock()
        monkeypatch.setattr("json_api_forge.client.asyncio.sleep", sleep)
        async with AsyncForgeClient("https://forge.test", **options) as client:
            await client.health()
        sleep.assert_awaited_once_with(3)
    else:
        sleep = Mock()
        monkeypatch.setattr("json_api_forge.client.time.sleep", sleep)
        with ForgeClient("https://forge.test", **options) as client:
            client.health()
        sleep.assert_called_once_with(3)
    assert len(attempts) == 2 and attempts[0] == attempts[1]


async def test_cancellation_during_retry_after_never_dispatches_again(monkeypatch):
    entered = asyncio.Event()
    calls = []

    async def wait(delay):
        assert delay == 3
        entered.set()
        await asyncio.Event().wait()

    def handle(request):
        calls.append(request)
        return httpx.Response(503, headers={"Retry-After": "Thu, 01 Jan 2026 12:00:03 GMT"}, json={})

    monkeypatch.setattr("json_api_forge.client.asyncio.sleep", wait)
    policy = RetryPolicy(max_backoff_seconds=5, utc_clock=utc_clock)
    async with AsyncForgeClient("https://forge.test", transport=httpx.MockTransport(handle), retry_policy=policy) as client:
        pending = asyncio.create_task(client.health())
        await asyncio.wait_for(entered.wait(), 2)
        pending.cancel()
        with pytest.raises(asyncio.CancelledError):
            await pending
    assert len(calls) == 1
