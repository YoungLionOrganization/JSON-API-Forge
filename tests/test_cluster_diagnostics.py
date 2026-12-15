import httpx
import pytest

import json_api_forge as sdk


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_cluster_diagnostics_omit_endpoint_and_remote_text(asynchronous):
    endpoints = [sdk.ForgeEndpoint(f"private-label-{i}", f"https://private-host-{i}.test") for i in range(2)]

    def factory(endpoint):
        def handle(request):
            if endpoint == endpoints[0]:
                raise httpx.ReadTimeout("private-transport-detail")
            return httpx.Response(503, json={"detail": "private-customer"}, headers={"X-Request-ID": "private-id"})

        client = sdk.AsyncForgeClient if asynchronous else sdk.ForgeClient
        return client(endpoint.base_url, transport=httpx.MockTransport(handle))

    with pytest.raises(sdk.ForgeClusterUnavailable) as caught:
        if asynchronous:
            async with sdk.AsyncForgeCluster(endpoints, client_factory=factory) as cluster:
                await cluster.request("GET", "private-path")
        else:
            with sdk.ForgeCluster(endpoints, client_factory=factory) as cluster:
                cluster.request("GET", "private-path")
    failed = caught.value
    assert "private" not in str(failed)
    assert "private" not in repr(failed.attempts)
    assert failed.reason == "exhausted"
    assert failed.attempts == (sdk.ClusterAttempt(0, "timeout"), sdk.ClusterAttempt(1, "http", 503))
