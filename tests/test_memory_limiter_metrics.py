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
