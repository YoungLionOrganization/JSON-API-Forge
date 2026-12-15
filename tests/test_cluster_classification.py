import httpx
import pytest

import json_api_forge as sdk


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("status", [401, 403, 422, 429, 500, 501, 505, 507, 599, 503])
async def test_permanent_or_ambiguous_response_stops_failover_without_opening_circuit(asynchronous, status):
    endpoints = [sdk.ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second")]
    calls = []

    def factory(endpoint):
        def handle(request):
            calls.append(endpoint.name)
            if len(calls) == 1:
                if status == 503:
                    return httpx.Response(status, content=b'{"id":1,"id":2}')
                return httpx.Response(status, json={})
            return httpx.Response(200, json={})

        client = sdk.AsyncForgeClient if asynchronous else sdk.ForgeClient
        policy = sdk.RetryPolicy(max_attempts=2, backoff_seconds=0) if status == 503 else None
        return client(endpoint.base_url, transport=httpx.MockTransport(handle), retry_policy=policy)

    options = dict(client_factory=factory, circuit_breaker=sdk.CircuitBreakerPolicy(failure_threshold=1))
    error = sdk.ForgeDuplicateJSONMemberError if status == 503 else sdk.ForgeHTTPError
    if asynchronous:
        async with sdk.AsyncForgeCluster(endpoints, **options) as cluster:
            with pytest.raises(error) as caught:
                await cluster.request("GET", "x")
            await cluster.request("GET", "x")
            await cluster.request("GET", "x")
    else:
        with sdk.ForgeCluster(endpoints, **options) as cluster:
            with pytest.raises(error) as caught:
                cluster.request("GET", "x")
            cluster.request("GET", "x")
            cluster.request("GET", "x")
    assert caught.value.status_code == status
    assert calls == ["first", "second", "first"]


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("status", [502, 503, 504])
async def test_gateway_or_unavailable_response_can_fail_over_and_open_circuit(asynchronous, status):
    endpoints = [sdk.ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second")]
    calls = []

    def factory(endpoint):
        def handle(request):
            calls.append(endpoint.name)
            return httpx.Response(status if endpoint == endpoints[0] else 200, json={})

        client = sdk.AsyncForgeClient if asynchronous else sdk.ForgeClient
        return client(endpoint.base_url, transport=httpx.MockTransport(handle))

    options = dict(client_factory=factory, circuit_breaker=sdk.CircuitBreakerPolicy(failure_threshold=1))
    if asynchronous:
        async with sdk.AsyncForgeCluster(endpoints, **options) as cluster:
            for _ in range(3):
                await cluster.request("GET", "x")
    else:
        with sdk.ForgeCluster(endpoints, **options) as cluster:
            for _ in range(3):
                cluster.request("GET", "x")
    assert calls == ["first", "second", "second", "second"]
