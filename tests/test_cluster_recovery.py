import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import httpx
import pytest

import json_api_forge as sdk

ENDPOINTS = [sdk.ForgeEndpoint("one", "https://one.test")]
POLICY = sdk.CircuitBreakerPolicy(failure_threshold=1, recovery_seconds=10)


@pytest.fixture
def clock(monkeypatch):
    now = [0]
    monkeypatch.setattr("json_api_forge.enterprise.time", SimpleNamespace(monotonic=lambda: now[0]))
    return now


def test_sync_one_recovery_probe_and_reopen(clock):
    entered, release = threading.Event(), threading.Event()
    calls = []

    def send(request):
        calls.append(clock[0])
        if len(calls) == 2:
            entered.set()
            assert release.wait(5)
        return httpx.Response(503 if len(calls) <= 2 else 200, json={})

    def factory(endpoint):
        return sdk.ForgeClient(endpoint.base_url, transport=httpx.MockTransport(send))

    with sdk.ForgeCluster(ENDPOINTS, circuit_breaker=POLICY, client_factory=factory) as cluster:

        def fail():
            with pytest.raises(sdk.ForgeClusterUnavailable) as caught:
                cluster.request("GET", "x")
            return caught.value.reason

        assert fail() == "exhausted"
        clock[0] = 10
        with ThreadPoolExecutor(5) as pool:
            probe = pool.submit(fail)
            try:
                assert entered.wait(5)
                assert list(pool.map(lambda _: fail(), range(12))) == ["circuits_open"] * 12
            finally:
                release.set()
            assert probe.result() == "exhausted"
        clock[0] = 19
        assert fail() == "circuits_open"
        clock[0] = 20
        assert cluster.request("GET", "x").status_code == 200
        assert cluster.request("GET", "x").status_code == 200
        assert calls == [0, 10, 20, 20]


async def test_async_cancelled_probe_releases_admission(clock):
    entered = asyncio.Event()
    calls = []

    async def send(request):
        calls.append(clock[0])
        if len(calls) == 2:
            entered.set()
            await asyncio.Event().wait()
        return httpx.Response(503 if len(calls) == 1 else 200, json={})

    def factory(endpoint):
        return sdk.AsyncForgeClient(endpoint.base_url, transport=httpx.MockTransport(send))

    async with sdk.AsyncForgeCluster(ENDPOINTS, circuit_breaker=POLICY, client_factory=factory) as cluster:

        async def fail():
            with pytest.raises(sdk.ForgeClusterUnavailable) as caught:
                await cluster.request("GET", "x")
            return caught.value.reason

        assert await fail() == "exhausted"
        clock[0] = 10
        probe = asyncio.create_task(cluster.request("GET", "x"))
        try:
            await asyncio.wait_for(entered.wait(), 5)
            assert await asyncio.gather(*(fail() for _ in range(12))) == ["circuits_open"] * 12
        finally:
            probe.cancel()
            with pytest.raises(asyncio.CancelledError):
                await probe
        assert (await cluster.request("GET", "x")).status_code == 200
        assert calls == [0, 10, 10]


def test_stale_success_cannot_close_newly_opened_circuit(clock):
    entered, release = threading.Event(), threading.Event()

    def send(request):
        if request.url.path.endswith("slow"):
            entered.set()
            assert release.wait(5)
            return httpx.Response(200, json={})
        return httpx.Response(503, json={})

    def factory(endpoint):
        return sdk.ForgeClient(endpoint.base_url, transport=httpx.MockTransport(send))

    with sdk.ForgeCluster(ENDPOINTS, circuit_breaker=POLICY, client_factory=factory) as cluster, ThreadPoolExecutor(1) as pool:
        future = pool.submit(cluster.request, "GET", "slow")
        try:
            assert entered.wait(5)
            with pytest.raises(sdk.ForgeClusterUnavailable):
                cluster.request("GET", "fail")
        finally:
            release.set()
        future.result()
        with pytest.raises(sdk.ForgeClusterUnavailable) as caught:
            cluster.request("GET", "fail")
        assert caught.value.reason == "circuits_open"
