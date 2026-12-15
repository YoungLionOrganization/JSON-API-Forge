from __future__ import annotations

import asyncio
import json
import logging
from collections import defaultdict
from collections.abc import AsyncIterator
from contextlib import aclosing, asynccontextmanager
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException, WebSocket

from .settings import settings

log = logging.getLogger("json_api_forge.events")


async def _send_with_timeout(operation) -> None:
    # On Python 3.10 wait_for can lose disconnect cancellation when a send completes concurrently.
    task = asyncio.create_task(operation)
    try:
        done, _ = await asyncio.wait({task}, timeout=settings.realtime_send_timeout_seconds)
        if not done:
            raise asyncio.TimeoutError
    except BaseException:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        raise
    task.result()


@dataclass(eq=False)
class _SocketClient:
    websocket: WebSocket
    queue: asyncio.Queue
    sender: asyncio.Task | None = None


class EventHub:
    """In-process bounded best-effort pub/sub for a single worker."""

    def __init__(self):
        self._subscribers: dict[str, set[asyncio.Queue]] = defaultdict(set)
        self._websockets: dict[str, set[_SocketClient]] = defaultdict(set)
        self._lock = asyncio.Lock()
        self.dropped_messages = 0

    def _record_drop(self, channel: str) -> None:
        self.dropped_messages += 1
        if self.dropped_messages & (self.dropped_messages - 1) == 0:
            log.warning("Realtime queue overflow channel=%s dropped_total=%d", channel, self.dropped_messages)

    async def publish(self, channel: str, event: Any) -> int:
        async with self._lock:
            queues = list(self._subscribers.get(channel, ()))
            sockets = list(self._websockets.get(channel, ()))
        fanout = 0
        for queue in queues:
            try:
                queue.put_nowait(event)
                fanout += 1
            except asyncio.QueueFull:
                self._record_drop(channel)
        for client in sockets:
            try:
                client.queue.put_nowait(event)
                fanout += 1
            except asyncio.QueueFull:
                self._record_drop(channel)
        return fanout

    async def subscribe(self, channel: str, queue_size: int, max_subscribers: int | None = None) -> AsyncIterator[Any]:
        queue = asyncio.Queue(maxsize=queue_size)
        async with self._lock:
            if max_subscribers is not None and len(self._subscribers[channel]) >= max_subscribers:
                raise HTTPException(status_code=503, detail="SSE connection limit reached", headers={"Retry-After": "1"})
            self._subscribers[channel].add(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            async with self._lock:
                self._subscribers[channel].discard(queue)

    async def _socket_sender(self, channel: str, client: _SocketClient) -> None:
        try:
            while True:
                event = await client.queue.get()
                await _send_with_timeout(client.websocket.send_json(event))
        except asyncio.TimeoutError:
            log.warning("Realtime WebSocket send timed out")
            try:
                await _send_with_timeout(client.websocket.close(code=1013))
            except Exception as exc:
                log.warning("Realtime WebSocket close failed error_type=%s", type(exc).__name__)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log.debug("Realtime WebSocket sender stopped error_type=%s", type(exc).__name__)
        finally:
            async with self._lock:
                self._websockets[channel].discard(client)

    async def connect_ws(self, channel: str, websocket: WebSocket, queue_size: int = 256, max_connections: int | None = None) -> None:
        client = _SocketClient(websocket=websocket, queue=asyncio.Queue(maxsize=queue_size))
        async with self._lock:
            if max_connections is not None and len(self._websockets[channel]) >= max_connections:
                raise HTTPException(status_code=503, detail="WebSocket connection limit reached", headers={"Retry-After": "1"})
            self._websockets[channel].add(client)
        try:
            await websocket.accept()
            client.sender = asyncio.create_task(self._socket_sender(channel, client), name=f"forge-ws-sender-{channel}")
        except BaseException:
            async with self._lock:
                self._websockets[channel].discard(client)
            raise

    async def disconnect_ws(self, channel: str, websocket: WebSocket) -> None:
        client = None
        async with self._lock:
            for candidate in list(self._websockets.get(channel, ())):
                if candidate.websocket is websocket:
                    client = candidate
                    self._websockets[channel].discard(candidate)
                    break
        if client and client.sender:
            client.sender.cancel()
            await asyncio.gather(client.sender, return_exceptions=True)

    async def ping(self) -> bool:
        return True

    async def close(self) -> None:
        clients = [client for values in self._websockets.values() for client in values]
        for client in clients:
            if client.sender:
                client.sender.cancel()
        if clients:
            await asyncio.gather(*(client.sender for client in clients if client.sender), return_exceptions=True)
        self._websockets.clear()
        self._subscribers.clear()


class RedisEventHub(EventHub):
    def __init__(self, url: str, prefix: str, project_slug: str):
        super().__init__()
        from redis.asyncio import from_url

        self.redis = from_url(url, encoding="utf-8", decode_responses=True)
        self.prefix = f"{prefix}:{project_slug}"
        self._listeners = {}
        self._listener_ready = {}
        self._listener_lock = asyncio.Lock()
        self._users: dict[str, int] = {}
        self._retiring: set[asyncio.Task] = set()

    def _redis_channel(self, channel: str) -> str:
        return f"{self.prefix}:{channel}"

    async def _ensure_listener(self, channel: str) -> None:
        async with self._listener_lock:
            task = self._listeners.get(channel)
            ready = self._listener_ready.get(channel)
            if not task or task.done():
                ready = asyncio.Event()
                self._listener_ready[channel] = ready
                task = asyncio.create_task(self._listen(channel, ready), name=f"forge-redis-event-{channel}")
                self._listeners[channel] = task
        if ready is None:
            raise RuntimeError(f"Redis listener readiness state was not created for {channel!r}")
        ready_waiter = asyncio.create_task(ready.wait(), name=f"forge-redis-ready-{channel}")
        try:
            done, _ = await asyncio.wait({ready_waiter, task}, timeout=5.0, return_when=asyncio.FIRST_COMPLETED)
            if task in done:
                task.result()
                raise RuntimeError(f"Redis event listener stopped for channel {channel!r}")
            if ready_waiter in done and ready_waiter.result():
                return
            if ready.is_set():
                return
            raise RuntimeError(f"Redis event listener did not become ready for channel {channel!r}")
        finally:
            if not ready_waiter.done():
                ready_waiter.cancel()
                await asyncio.gather(ready_waiter, return_exceptions=True)

    async def _listen(self, channel: str, ready: asyncio.Event) -> None:
        pubsub = self.redis.pubsub()
        try:
            await pubsub.subscribe(self._redis_channel(channel))
            ready.set()
            async for message in pubsub.listen():
                if message.get("type") != "message":
                    continue
                try:
                    event = json.loads(message["data"])
                except Exception:
                    event = {"event": message["data"]}
                await super().publish(channel, event)
        except asyncio.CancelledError:
            raise
        finally:
            try:
                await pubsub.unsubscribe(self._redis_channel(channel))
            finally:
                await pubsub.aclose()

    @asynccontextmanager
    async def _use_listener(self, channel: str, *, publishing: bool = False):
        self._users[channel] = self._users.get(channel, 0) + 1
        try:
            await self._ensure_listener(channel)
            yield
        finally:
            self._users[channel] -= 1
            if not self._users[channel]:
                del self._users[channel]
                await self._retire_idle(channel, publishing=publishing)

    def _retired(self, task):
        self._retiring.discard(task)
        if not task.cancelled() and (error := task.exception()) is not None:
            log.error("Redis listener stopped error_type=%s", type(error).__name__)

    async def _retire_idle(self, channel: str, *, publishing: bool = False):
        if channel in self._users or self._websockets.get(channel):
            return
        self._websockets.pop(channel, None)
        self._subscribers.pop(channel, None)
        self._listener_ready.pop(channel, None)
        task = self._listeners.pop(channel, None)
        if task is not None:
            self._retiring.add(task)
            task.add_done_callback(self._retired)
            task.cancel()
            if not publishing or len(self._retiring) > 1:
                await asyncio.gather(task, return_exceptions=True)

    async def publish(self, channel: str, event: Any) -> int:
        async with self._use_listener(channel, publishing=True):
            return int(await self.redis.publish(self._redis_channel(channel), json.dumps(event, separators=(",", ":"), default=str)))

    async def subscribe(self, channel: str, queue_size: int, max_subscribers: int | None = None) -> AsyncIterator[Any]:
        async with self._use_listener(channel):
            async with aclosing(super().subscribe(channel, queue_size, max_subscribers=max_subscribers)) as events:
                async for event in events:
                    yield event

    async def connect_ws(self, channel: str, websocket: WebSocket, queue_size: int = 256, max_connections: int | None = None) -> None:
        async with self._use_listener(channel):
            await super().connect_ws(channel, websocket, queue_size=queue_size, max_connections=max_connections)

    async def disconnect_ws(self, channel: str, websocket: WebSocket) -> None:
        await super().disconnect_ws(channel, websocket)
        await self._retire_idle(channel)

    async def _socket_sender(self, channel: str, client: _SocketClient) -> None:
        try:
            await super()._socket_sender(channel, client)
        finally:
            await self._retire_idle(channel)

    async def ping(self) -> bool:
        return bool(await self.redis.ping())

    async def close(self) -> None:
        listeners = list(self._listeners.values())
        self._listeners.clear()
        self._listener_ready.clear()
        for task in listeners:
            task.cancel()
        await asyncio.gather(*listeners, *self._retiring, return_exceptions=True)
        await super().close()
        await self.redis.aclose()


def build_event_hub(backend: str, redis_url: str | None, prefix: str, project_slug: str):
    if backend == "memory":
        return EventHub()
    if not redis_url:
        raise RuntimeError("realtime.backend='redis' requires REDIS_URL")
    return RedisEventHub(redis_url, prefix, project_slug)


def sse_encode(event: Any) -> bytes:
    return ("data: " + json.dumps(event, separators=(",", ":"), default=str) + "\n\n").encode("utf-8")
