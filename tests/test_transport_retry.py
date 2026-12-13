import ssl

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
@pytest.mark.parametrize(
    "kind,cause,transient",
    [
        (httpx.ConnectError, ssl.SSLCertVerificationError, False),
        (httpx.ConnectError, ssl.SSLError, False),
        (httpx.UnsupportedProtocol, None, False),
        (httpx.LocalProtocolError, None, False),
        (httpx.RemoteProtocolError, None, False),
        (httpx.DecodingError, None, False),
        (httpx.ProxyError, None, False),
        (httpx.ReadError, ConnectionResetError, True),
        (httpx.ConnectTimeout, None, True),
        (httpx.PoolTimeout, None, True),
    ],
)
async def test_read_retry_and_failover_use_same_failure_classifier(asynchronous, kind, cause, transient):
    calls = []

    def factory(endpoint):
        def handle(request):
            calls.append(endpoint.name)
            if endpoint.name == "first":
                if cause:
                    try:
                        raise cause("fixture")
                    except OSError as exc:
                        raise kind("connection failed", request=request) from exc
                raise kind("fixture", request=request)
            return httpx.Response(200, json={"ok": True})

        client = AsyncForgeClient if asynchronous else ForgeClient
        return client(endpoint.base_url, transport=httpx.MockTransport(handle), retry_policy=RetryPolicy(max_attempts=2, backoff_seconds=0))

    endpoints = [ForgeEndpoint(name, f"https://{name}.test") for name in ("first", "second")]
    try:
        if asynchronous:
            async with AsyncForgeCluster(endpoints, client_factory=factory) as cluster:
                result = await cluster.request("GET", "health")
        else:
            with ForgeCluster(endpoints, client_factory=factory) as cluster:
                result = cluster.request("GET", "health")
    except ForgeTransportError as exc:
        assert not transient
        assert isinstance(exc.__cause__, kind)
        assert calls == ["first"]
    else:
        assert transient
        assert result.data == {"ok": True}
        assert calls == ["first", "first", "second"]
