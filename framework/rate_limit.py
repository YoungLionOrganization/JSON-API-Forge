from __future__ import annotations

import asyncio
import logging
import math
import time
from dataclasses import dataclass
from hashlib import sha256
from typing import TYPE_CHECKING

from fastapi import HTTPException

from .observability import observe_memory_limiter_buckets, observe_memory_limiter_overflow, observe_memory_limiter_rejection

if TYPE_CHECKING:
    from .runtime import ProjectRuntime

log = logging.getLogger("json_api_forge")


async def enforce_rate_limit(
    runtime: ProjectRuntime, identity: str, limit: int, window: int, burst: int | None, *, overflow_policy: str = "global"
) -> None:
    try:
        await runtime.limiter.check(identity, limit, window, burst, overflow_policy=overflow_policy)
    except HTTPException:
        raise
    except Exception as exc:
        if runtime.config.rate_limit.fail_open:
            log.warning("Rate limiter unavailable; fail_open=true project=%s error=%s", runtime.config.slug, type(exc).__name__)
            return
        raise HTTPException(status_code=503, detail="Rate limiter is temporarily unavailable", headers={"Retry-After": "1"}) from exc


@dataclass(slots=True)
class Bucket:
    tokens: float
    updated: float
    last_seen: float
    safe_expire_at: float = 0.0


class MemoryRateLimiter:
    MAX_OVERFLOW_POLICIES = 128

    def __init__(self, *, max_buckets: int = 50_000, idle_ttl_seconds: int = 600, cleanup_interval_seconds: int = 30):
        self.max_buckets = max(100, int(max_buckets))
        self.idle_ttl_seconds = max(10, int(idle_ttl_seconds))
        self.cleanup_interval_seconds = max(1, int(cleanup_interval_seconds))
        self._buckets: dict[str, Bucket] = {}
        self._overflow_buckets: dict[tuple[str, int, int, int], Bucket] = {}
        self._lock = asyncio.Lock()
        self._next_cleanup = time.monotonic() + self.cleanup_interval_seconds
        self._reported_buckets = (0, 0)

    def _report_occupancy(self) -> None:
        counts = (len(self._buckets), len(self._overflow_buckets))
        if counts != self._reported_buckets:
            observe_memory_limiter_buckets(counts[0] - self._reported_buckets[0], counts[1] - self._reported_buckets[1])
            self._reported_buckets = counts

    def _cleanup_locked(self, now: float) -> None:
        if now < self._next_cleanup and len(self._buckets) <= self.max_buckets:
            return
        for key in [k for k, b in self._buckets.items() if b.safe_expire_at <= now]:
            self._buckets.pop(key, None)
        for policy in [p for p, b in self._overflow_buckets.items() if b.safe_expire_at <= now]:
            self._overflow_buckets.pop(policy)
        self._next_cleanup = now + self.cleanup_interval_seconds

    async def check(
        self, identity: str, limit: int, window_seconds: int, burst: int | None = None, *, overflow_policy: str = "global"
    ) -> None:
        capacity = float(burst or limit)
        refill = float(limit) / max(float(window_seconds), 1.0)
        safe_idle = max(float(self.idle_ttl_seconds), capacity / refill)
        async with self._lock:
            now = time.monotonic()
            self._cleanup_locked(now)
            bucket = self._buckets.get(identity)
            overflow = bucket is None and len(self._buckets) >= self.max_buckets
            if overflow:
                observe_memory_limiter_overflow()
                policy = (overflow_policy, limit, window_seconds, burst or limit)
                bucket = self._overflow_buckets.get(policy)
                if bucket is None:
                    if len(self._overflow_buckets) >= self.MAX_OVERFLOW_POLICIES:
                        self._report_occupancy()
                        observe_memory_limiter_rejection(overflow=True)
                        raise HTTPException(
                            status_code=503,
                            detail="Rate limiter policy capacity exhausted",
                            headers={"Retry-After": str(max(1, math.ceil(self._next_cleanup - now)))},
                        )
                    bucket = self._overflow_buckets[policy] = Bucket(capacity, now, now)
            elif bucket is None:
                bucket = self._buckets[identity] = Bucket(capacity, now, now)
            self._report_occupancy()
            bucket.tokens = min(capacity, bucket.tokens + (now - bucket.updated) * refill)
            bucket.updated = now
            bucket.last_seen = now
            bucket.safe_expire_at = now + safe_idle
            if bucket.tokens < 1.0:
                observe_memory_limiter_rejection(overflow=overflow)
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded",
                    headers={"Retry-After": str(max(1, math.ceil((1.0 - bucket.tokens) / refill)))},
                )
            bucket.tokens -= 1.0

    async def ping(self) -> bool:
        return True

    async def close(self) -> None:
        async with self._lock:
            self._buckets.clear()
            self._overflow_buckets.clear()
            self._report_occupancy()


class RedisRateLimiter:
    TIMEOUT_SECONDS = 1.0
    LUA = """
    local key = KEYS[1]
    local rate = tonumber(ARGV[1])
    local capacity = tonumber(ARGV[2])
    local ttl = tonumber(ARGV[3])
    local t = redis.call('TIME')
    local now = tonumber(t[1]) + (tonumber(t[2]) / 1000000.0)
    local data = redis.call('HMGET', key, 'tokens', 'ts')
    local tokens = tonumber(data[1]); local ts = tonumber(data[2])
    if tokens == nil then tokens = capacity end
    if ts == nil then ts = now end
    if now < ts then ts = now end
    tokens = math.min(capacity, tokens + (now - ts) * rate)
    local allowed = 0
    if tokens >= 1 then tokens = tokens - 1; allowed = 1 end
    redis.call('HSET', key, 'tokens', tokens, 'ts', now)
    redis.call('EXPIRE', key, ttl)
    return {allowed, tostring(tokens)}
    """

    def __init__(self, url: str, *, prefix: str = "json-api-forge:rl"):
        from redis.asyncio import from_url
        from redis.asyncio.retry import Retry
        from redis.backoff import NoBackoff

        # The Lua script may already have charged a token when a reply is lost.
        self.redis = from_url(
            url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=self.TIMEOUT_SECONDS,
            socket_timeout=self.TIMEOUT_SECONDS,
            retry=Retry(NoBackoff(), 0),
        )
        self.prefix = prefix.rstrip(":")

    async def check(
        self, identity: str, limit: int, window_seconds: int, burst: int | None = None, *, overflow_policy: str = "global"
    ) -> None:
        capacity = float(burst or limit)
        rate = float(limit) / max(float(window_seconds), 1.0)
        digest = sha256(identity.encode()).hexdigest()[:40]
        key = f"{self.prefix}:{digest}"
        ttl = max(2, math.ceil(capacity / rate) + max(1, int(window_seconds)))
        allowed, tokens = await asyncio.wait_for(self.redis.eval(self.LUA, 1, key, rate, capacity, ttl), timeout=self.TIMEOUT_SECONDS)
        if int(allowed) != 1:
            raise HTTPException(
                status_code=429, detail="Rate limit exceeded", headers={"Retry-After": str(max(1, math.ceil((1.0 - float(tokens)) / rate)))}
            )

    async def ping(self) -> bool:
        return bool(await asyncio.wait_for(self.redis.ping(), timeout=self.TIMEOUT_SECONDS))

    async def close(self) -> None:
        await self.redis.aclose()
