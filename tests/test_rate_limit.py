import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from framework.rate_limit import MemoryRateLimiter, RedisRateLimiter, enforce_rate_limit


def test_memory_token_bucket_rejects_over_burst():
    async def run():
        limiter = MemoryRateLimiter()
        await limiter.check("x", 1, 60, 1)
        try:
            await limiter.check("x", 1, 60, 1)
        except HTTPException as exc:
            assert exc.status_code == 429
        else:
            raise AssertionError("expected rate limit")

    asyncio.run(run())


def test_memory_cleanup_and_redis_limiter_lifecycle(monkeypatch):
    class Redis:
        def __init__(self):
            self.allowed = 1
            self.closed = False

        async def eval(self, *_args):
            return [self.allowed, "0.25"]

        async def ping(self):
            return True

        async def aclose(self):
            self.closed = True

    redis = Redis()
    monkeypatch.setattr("redis.asyncio.from_url", lambda *_args, **_kwargs: redis)

    async def run():
        memory = MemoryRateLimiter(max_buckets=100)
        await memory.check("expired", 10, 1)
        memory._buckets["expired"].safe_expire_at = 0
        memory._next_cleanup = 0
        await memory.check("current", 10, 1)
        assert "expired" not in memory._buckets
        assert await memory.ping()
        await memory.close()

        limiter = RedisRateLimiter("redis://test", prefix="forge:")
        await limiter.check("identity", 10, 60, 2)
        assert await limiter.ping()
        redis.allowed = 0
        with pytest.raises(HTTPException) as denied:
            await limiter.check("identity", 10, 60, 2)
        assert denied.value.status_code == 429
        await limiter.close()
        assert redis.closed

    asyncio.run(run())


@pytest.mark.parametrize("fail_open", [False, True])
async def test_redis_limiter_recovery_and_health(monkeypatch, fail_open):
    from framework.readiness import check_runtime

    monkeypatch.setattr(RedisRateLimiter, "TIMEOUT_SECONDS", 0.05)
    limiter = RedisRateLimiter("redis://localhost")
    runtime = SimpleNamespace(
        config=SimpleNamespace(slug="demo", rate_limit=SimpleNamespace(fail_open=fail_open)),
        limiter=limiter,
        registry=None,
        mongo_registry=None,
        cache=None,
        event_hub=None,
        available=True,
        error_type=None,
    )
    attempts = []

    async def command(*args):
        attempts.append(state)
        if state == "disconnect":
            raise ConnectionError("offline")
        if state == "timeout":
            await asyncio.sleep(0.5)
        return [int(state != "denied"), "0"]

    monkeypatch.setattr(limiter.redis, "eval", command)
    monkeypatch.setattr(limiter.redis, "ping", command)
    try:
        for state in ("ok", "disconnect", "timeout", "reconnected", "denied"):
            outage = state in ("disconnect", "timeout")
            if state == "denied" or (outage and not fail_open):
                with pytest.raises(HTTPException) as exc:
                    await enforce_rate_limit(runtime, "principal", 1, 60, 1)
                assert exc.value.status_code == (503 if outage else 429)
                assert exc.value.headers["Retry-After"] == ("1" if outage else "60")
            else:
                await enforce_rate_limit(runtime, "principal", 1, 60, 1)
            healthy, report = await check_runtime(runtime, detailed=False, semaphore=asyncio.Semaphore(1), timeout=1)
            assert healthy is not outage
            assert report["services"]["rate_limit"] == ("error" if outage else "ok")
            assert attempts.count(state) == 2
    finally:
        await limiter.close()
