import httpx
import pytest

import json_api_forge as sdk

ENDPOINTS = [sdk.ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second", "third")]


@pytest.mark.parametrize("cluster", [sdk.ForgeCluster, sdk.AsyncForgeCluster])
@pytest.mark.parametrize(
    "option,value",
    [("total_timeout", 0), ("total_timeout", float("inf")), ("max_attempts", 1.5), ("max_attempts", True), ("max_attempts", 0)],
)
def test_invalid_cluster_budget_before_factory(cluster, option, value):
    with pytest.raises(ValueError):
        cluster(ENDPOINTS, **{option: value}, client_factory=lambda _: pytest.fail("allocated client"))


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("deadline", [False, True])
async def test_cluster_budget_counts_retries_across_all_endpoints(monkeypatch, asynchronous, deadline):
    calls = []
    clock = [10.0]
    monkeypatch.setattr("json_api_forge._deadline.monotonic", lambda: clock[0])

    def factory(endpoint):
        def handle(request):
            calls.append((endpoint.name, request.headers["X-Request-ID"], request.extensions["timeout"]["read"]))
            clock[0] += 1
            return httpx.Response(503, json={"detail": "busy"})

        client = sdk.AsyncForgeClient if asynchronous else sdk.ForgeClient
        local = sdk.RetryPolicy(max_attempts=2, total_timeout=9, backoff_seconds=0)
        return client(endpoint.base_url, retry_policy=local, transport=httpx.MockTransport(handle))

    options = dict(client_factory=factory, total_timeout=3 if deadline else 8, max_attempts=6 if deadline else 3)
    error = sdk.ForgeDeadlineExceeded if deadline else sdk.ForgeClusterUnavailable
    with pytest.raises(error) as raised:
        if asynchronous:
            async with await sdk.AsyncForgeCluster.create(ENDPOINTS, **options) as client:
                await client.request("GET", "health")
        else:
            with sdk.ForgeCluster(ENDPOINTS, **options) as client:
                client.request("GET", "health")
    assert [item[0] for item in calls] == ["first", "first", "second"]
    assert len({item[1] for item in calls}) == 1
    assert [item[2] for item in calls] == ([3, 2, 1] if deadline else [8, 7, 6])
    if deadline:
        assert isinstance(raised.value.__cause__, sdk.ForgeHTTPError)
    else:
        assert raised.value.reason == "attempt_limit"
        assert "endpoint[1]" in str(raised.value) and "503" in str(raised.value)


def test_each_request_gets_a_fresh_budget_and_keeps_shorter_endpoint_limit():
    calls = []

    def factory(endpoint):
        def handle(request):
            calls.append(request.extensions["timeout"]["connect"])
            return httpx.Response(200, json={})

        return sdk.ForgeClient(endpoint.base_url, retry_policy=sdk.RetryPolicy(total_timeout=2), transport=httpx.MockTransport(handle))

    with sdk.ForgeCluster(ENDPOINTS, max_attempts=1, total_timeout=10, client_factory=factory) as cluster:
        cluster.request("GET", "health")
        cluster.request("GET", "health")
    assert len(calls) == 2 and all(0 < timeout <= 2 for timeout in calls)
