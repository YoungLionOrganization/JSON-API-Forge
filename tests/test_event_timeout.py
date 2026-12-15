import asyncio

import pytest

from framework.events import EventHub
from framework.settings import settings


@pytest.mark.parametrize("stalled_close", [False, True])
async def test_nonreading_socket_releases_capacity(monkeypatch, stalled_close):
    monkeypatch.setattr(settings, "realtime_send_timeout_seconds", 0.02)
    started = asyncio.Event()
    stopped = asyncio.Event()
    codes = []

    class SlowSocket:
        async def accept(self):
            pass

        async def send_json(self, event):
            started.set()
            try:
                await asyncio.Future()
            finally:
                stopped.set()

        async def close(self, code):
            codes.append(code)
            if stalled_close:
                await asyncio.Future()

    hub = EventHub()
    try:
        await hub.connect_ws("news", SlowSocket(), max_connections=1)
        task = next(iter(hub._websockets["news"])).sender
        assert await hub.publish("news", {"id": 1}) == 1
        await asyncio.wait_for(started.wait(), 1)
        _, pending = await asyncio.wait({task}, timeout=1)
        assert not pending and stopped.is_set()
        assert codes == [1013]
        assert await hub.publish("news", {"id": 2}) == 0
        replacement = SlowSocket()
        await hub.connect_ws("news", replacement, max_connections=1)
        await hub.disconnect_ws("news", replacement)
        assert codes == [1013]
    finally:
        await hub.close()


async def test_disconnect_when_send_completes_does_not_lose_cancellation():
    sent = asyncio.Event()

    class Socket:
        async def accept(self):
            pass

        async def send_json(self, event):
            sent.set()

    hub = EventHub()
    socket = Socket()
    await hub.connect_ws("updates", socket)
    sender = next(iter(hub._websockets["updates"])).sender
    try:
        await hub.publish("updates", {"n": 1})
        await asyncio.wait_for(sent.wait(), 1)
        await asyncio.wait_for(hub.disconnect_ws("updates", socket), 1)
        assert sender.done()
    finally:
        await hub.close()
