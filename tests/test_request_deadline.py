import asyncio
from unittest.mock import AsyncMock, Mock

import httpx
import pytest

import json_api_forge as sdk


@pytest.mark.parametrize("value", [True, False, 0, -1, "1", float("nan"), float("inf"), 10**500])
def test_deadline_must_be_positive_and_finite(value):
    with pytest.raises(ValueError):
        sdk.RetryPolicy(total_timeout=value)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("transport_error", [False, True])
async def test_backoff_and_attempts_share_deadline(monkeypatch, asynchronous, transport_error):
    policy = sdk.RetryPolicy(total_timeout=5, max_attempts=4, backoff_seconds=1, jitter_ratio=0)
    clock = [10.0]
    monkeypatch.setattr("json_api_forge._deadline.monotonic", lambda: clock[0])
    limits = []

    def handle(request):
        limits.append(request.extensions["timeout"])
        clock[0] += 1.5
        if transport_error:
            raise httpx.ReadError("read interrupted")
        return httpx.Response(503, json={"detail": "busy"}, headers={"X-Request-ID": "trace"})

    def advance(delay):
        clock[0] += delay

    options = dict(retry_policy=policy, transport=httpx.MockTransport(handle), timeout=4)
    with pytest.raises(sdk.ForgeDeadlineExceeded) as raised:
        if asynchronous:
            sleep = AsyncMock(side_effect=advance)
            monkeypatch.setattr("json_api_forge.client.asyncio.sleep", sleep)
            async with sdk.AsyncForgeClient("https://forge.test", **options) as client:
                await client.health()
        else:
            sleep = Mock(side_effect=advance)
            monkeypatch.setattr("json_api_forge.client.time.sleep", sleep)
            with sdk.ForgeClient("https://forge.test", **options) as client:
                client.health()
    sleep.assert_called_once_with(1)
    assert [set(timeout.values()) for timeout in limits] == [{4}, {2.5}]
    assert clock[0] == 14
    cause = raised.value.__cause__
    if transport_error:
        assert isinstance(cause, sdk.ForgeTransportError)
        assert "read interrupted" in str(cause)
    else:
        assert isinstance(cause, sdk.ForgeHTTPError)
        assert cause.request_id == "trace" and cause.status_code == 503


def test_slow_sync_stream_stops_at_boundary_and_closes(monkeypatch):
    clock = [0]
    closed = []

    class Slow(httpx.SyncByteStream):
        def __iter__(self):
            clock[0] += 1
            yield b"{"
            pytest.fail("read past deadline")

        def close(self):
            closed.append(True)

    policy = sdk.RetryPolicy(total_timeout=1)
    monkeypatch.setattr("json_api_forge._deadline.monotonic", lambda: clock[0])
    transport = httpx.MockTransport(lambda _: httpx.Response(200, stream=Slow()))
    with sdk.ForgeClient("https://forge.test", retry_policy=policy, transport=transport) as client:
        with pytest.raises(sdk.ForgeDeadlineExceeded):
            client.health()
    assert closed == [True]


async def test_async_deadline_interrupts_blocked_stream_and_drains_cleanup():
    closed = []

    class Slow(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b"{"
            await asyncio.Event().wait()

        async def aclose(self):
            await asyncio.sleep(0)
            closed.append(True)

    transport = httpx.MockTransport(lambda _: httpx.Response(200, stream=Slow()))
    async with sdk.AsyncForgeClient("https://forge.test", retry_policy=sdk.RetryPolicy(total_timeout=0.1), transport=transport) as client:
        with pytest.raises(sdk.ForgeDeadlineExceeded):
            await asyncio.wait_for(client.health(), 3)
    assert closed == [True]
