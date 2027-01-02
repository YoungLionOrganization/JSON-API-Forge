from __future__ import annotations

import pytest
from fastapi import HTTPException
from prometheus_client.parser import text_string_to_metric_families

from framework.observability import metrics_payload
from framework.rate_limit import MemoryRateLimiter


def metric_value(name, **labels):
    payload, _ = metrics_payload()
    for family in text_string_to_metric_families(payload.decode()):
        for sample in family.samples:
            if sample.name == name and sample.labels == labels:
                return sample.value
    return 0


@pytest.mark.asyncio
async def test_memory_limiter_saturation_metrics_and_cleanup():
    buckets = "json_api_forge_memory_limiter_buckets"
    overflow = "json_api_forge_memory_limiter_overflow_total"
    rejected = "json_api_forge_memory_limiter_rejected_total"
    baseline_normal = metric_value(buckets, kind="normal")
    baseline_overflow = metric_value(buckets, kind="overflow")
    before_overflow = metric_value(overflow)
    before_rejected = metric_value(rejected, kind="overflow")
    limiter = MemoryRateLimiter(max_buckets=100)
    second = MemoryRateLimiter(max_buckets=100)
    try:
        for index in range(100):
            await limiter.check(f"identity-{index}", 1, 3600)
        await second.check("another", 1, 3600)
        assert metric_value(buckets, kind="normal") == baseline_normal + 101
        await limiter.check("overflow-first", 1, 3600)
        for index in range(10):
            with pytest.raises(HTTPException) as error:
                await limiter.check(f"overflow-{index}", 1, 3600)
            assert error.value.status_code == 429
        assert len(limiter._buckets) == 100 and len(limiter._overflow_buckets) == 1
        assert metric_value(buckets, kind="overflow") == baseline_overflow + 1
        assert metric_value(overflow) == before_overflow + 11
        assert metric_value(rejected, kind="overflow") == before_rejected + 10
        await limiter.close()
        assert metric_value(buckets, kind="normal") == baseline_normal + 1
        assert metric_value(buckets, kind="overflow") == baseline_overflow
        await limiter.close()
        assert metric_value(buckets, kind="normal") == baseline_normal + 1
    finally:
        await limiter.close()
        await second.close()
    assert metric_value(buckets, kind="normal") == baseline_normal
    assert metric_value(buckets, kind="overflow") == baseline_overflow


@pytest.mark.asyncio
async def test_overflow_capacity_never_reassigns_live_policy_debt(monkeypatch):
    from types import SimpleNamespace

    now = 100.0
    monkeypatch.setattr("framework.rate_limit.time", SimpleNamespace(monotonic=lambda: now))
    limiter = MemoryRateLimiter(max_buckets=100, idle_ttl_seconds=10, cleanup_interval_seconds=1)
    try:
        for i in range(100):
            await limiter.check(f"user-{i}", 1, 3600)
        for i in range(128):
            await limiter.check(f"overflow-{i}", i + 1, 60, 2)
        for i in range(256):
            with pytest.raises(HTTPException) as busy:
                await limiter.check(f"extra-{i}", 500 + i, 60, 2)
            assert busy.value.status_code == 503 and int(busy.value.headers["Retry-After"]) >= 1
        assert len(limiter._overflow_buckets) == 128
        for i in range(128):
            await limiter.check("last", i + 1, 60, 2)
            with pytest.raises(HTTPException) as denied:
                await limiter.check("next", i + 1, 60, 2)
            assert denied.value.status_code == 429
        now += 11
        await limiter.check("newcomer", 777, 60, 2)
        assert len(limiter._overflow_buckets) < 128
        with pytest.raises(HTTPException) as denied:
            await limiter.check("same-slow-policy", 1, 60, 2)
        assert denied.value.status_code == 429
        assert len(limiter._buckets) == 100
    finally:
        await limiter.close()


@pytest.mark.asyncio
async def test_equal_rate_overflow_scopes_are_independent():
    limiter = MemoryRateLimiter(max_buckets=100)
    try:
        for i in range(100):
            await limiter.check(str(i), 1, 3600)
        scopes = ("preauth", "global", "route:GET:/notes", "route:POST:/notes", "ws:public")
        for scope in scopes:
            await limiter.check("first", 1, 3600, overflow_policy=scope)
            with pytest.raises(HTTPException) as denied:
                await limiter.check("other", 1, 3600, 1, overflow_policy=scope)
            assert denied.value.status_code == 429
        assert len(limiter._overflow_buckets) == len(scopes)
    finally:
        await limiter.close()
