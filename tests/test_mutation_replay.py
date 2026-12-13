import httpx
import pytest

from json_api_forge import (
    AsyncForgeClient,
    AsyncForgeCluster,
    ForgeClient,
    ForgeCluster,
    ForgeEndpoint,
    ForgeTransportError,
    RetryPolicy,
)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("method,key", [("PUT", None), ("DELETE", None), ("POST", "one"), ("PATCH", "one")])
async def test_lost_write_response_stops_at_first_endpoint(asynchronous, method, key):
    committed = []

    def factory(endpoint):
        def handle(request):
            committed.append(request.url.host)
            raise httpx.ReadError("response lost", request=request)

        client = AsyncForgeClient if asynchronous else ForgeClient
        return client(endpoint.base_url, transport=httpx.MockTransport(handle), retry_policy=RetryPolicy(backoff_seconds=0))

    endpoints = [ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second")]
    with pytest.raises(ForgeTransportError, match="response lost"):
        if asynchronous:
            async with AsyncForgeCluster(endpoints, client_factory=factory) as cluster:
                await cluster.request(method, "items", idempotency_key=key)
        else:
            with ForgeCluster(endpoints, client_factory=factory) as cluster:
                cluster.request(method, "items", idempotency_key=key)
    assert committed == ["first.test"]


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("opt_in", [False, True])
async def test_transactional_operation_retries_only_by_contract(asynchronous, opt_in):
    payload = {"items": [1]}
    attempts = []
    ledger = {}

    def handle(request):
        key = request.headers["Idempotency-Key"]
        attempts.append((request.headers["X-Request-ID"], key, request.content))
        if key not in ledger:
            ledger[key] = request.content
            payload["items"].append(2)
            raise httpx.ReadError("response lost", request=request)
        assert ledger[key] == request.content
        return httpx.Response(200, json={}, headers={"X-Forge-Idempotent-Replay": "true"})

    kwargs = dict(transport=httpx.MockTransport(handle), retry_policy=RetryPolicy(backoff_seconds=0))
    options = {"idempotency_key": "one", "retry_idempotent_operation": opt_in}
    try:
        if asynchronous:
            async with AsyncForgeClient("https://forge.test", **kwargs) as client:
                result = await client.call_operation("demo", "apply", payload, **options)
        else:
            with ForgeClient("https://forge.test", **kwargs) as client:
                result = client.call_operation("demo", "apply", payload, **options)
    except ForgeTransportError:
        assert not opt_in
    else:
        assert opt_in and result.idempotent_replay
    assert len(attempts) == (2 if opt_in else 1)
    assert len(set(attempts)) == 1
    assert len(ledger) == 1


@pytest.mark.parametrize(
    "path,key,body",
    [
        ("api/p/v1/rpc/pay", None, {}),
        ("api/p/v1/rpc/pay", " ", {}),
        ("api/p/v1/rpc/pay", "x" * 201, {}),
        ("api/p/v1/rpc/pay", "once", None),
        ("api/p/v1/items/_batch", "once", {}),
        ("api/p/v1/rpc/_batch", "once", {}),
        ("api/p/v1/items", "once", {}),
    ],
)
def test_invalid_replay_contract_fails_before_dispatch(path, key, body):
    with ForgeClient("https://forge.test", transport=httpx.MockTransport(lambda _: pytest.fail("unexpected dispatch"))) as client:
        with pytest.raises(ValueError, match="retry_idempotent_operation"):
            client.request("POST", path, json_body=body, idempotency_key=key, retry_idempotent_operation=True)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_rpc_contract_does_not_authorize_a_second_ledger(asynchronous):
    calls = []

    def factory(endpoint):
        def handle(request):
            calls.append(endpoint.name)
            raise httpx.ReadError("response lost", request=request)

        client = AsyncForgeClient if asynchronous else ForgeClient
        return client(endpoint.base_url, transport=httpx.MockTransport(handle), retry_policy=RetryPolicy(max_attempts=2, backoff_seconds=0))

    endpoints = [ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second")]
    options = dict(json_body={}, idempotency_key="one", retry_idempotent_operation=True)
    with pytest.raises(ForgeTransportError):
        if asynchronous:
            async with AsyncForgeCluster(endpoints, client_factory=factory) as cluster:
                await cluster.request("POST", "api/demo/v1/rpc/apply", **options)
        else:
            with ForgeCluster(endpoints, client_factory=factory) as cluster:
                cluster.request("POST", "api/demo/v1/rpc/apply", **options)
    assert calls == ["first", "first"]
