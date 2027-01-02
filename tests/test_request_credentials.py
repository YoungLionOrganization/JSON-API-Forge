import httpx
import pytest

from json_api_forge import AsyncForgeClient, AsyncForgeCluster, ForgeClient, ForgeCluster, ForgeEndpoint

BASE = "https://forge.test"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "options,headers",
    [
        ({"api_key": "private"}, {"aUthORization": "Bearer second"}),
        ({}, {"Authorization": "Bearer first", "authorization": "Bearer second"}),
        ({"bearer_token": "first"}, {"AUTHORIZATION": "Bearer second"}),
        ({"bearer_token": "first"}, {"x-aPi-key": "second"}),
        ({}, {"Authorization": "Bearer first, Bearer second"}),
        ({}, {"cOOkIe": "session=private"}),
        ({}, {"PrOxY-AuThOrIzAtIon": "Bearer other"}),
        ({"api_key": "private"}, {"x-forge-setup-token": "other"}),
        ({}, {"X-Forge-Setup-Token": "first", "Authorization": "Bearer second"}),
    ],
)
async def test_ambiguous_credentials_never_reach_transport(asynchronous, options, headers):
    transport = httpx.MockTransport(lambda request: pytest.fail("unexpected I/O"))
    if asynchronous:
        async with AsyncForgeClient(BASE, transport=transport, **options) as client:
            with pytest.raises(ValueError):
                await client.request("GET", "items", headers=headers)
    else:
        with ForgeClient(BASE, transport=transport, **options) as client:
            with pytest.raises(ValueError):
                client.request("GET", "items", headers=headers)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "options,headers,expected",
    [
        ({}, {}, ([], [])),
        ({"api_key": "app-key"}, {}, (["app-key"], [])),
        ({"bearer_token": "signed.value-1"}, {}, ([], ["Bearer signed.value-1"])),
        ({}, {"authorization": "Bearer per-request"}, ([], ["Bearer per-request"])),
    ],
)
async def test_request_uses_one_credential(asynchronous, options, headers, expected):
    seen = []

    def handler(request):
        seen.append((request.headers.get_list("x-api-key"), request.headers.get_list("authorization")))
        return httpx.Response(200, json={})

    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with AsyncForgeClient(BASE, transport=transport, **options) as client:
            await client.request("GET", "items", headers=headers)
    else:
        with ForgeClient(BASE, transport=transport, **options) as client:
            client.request("GET", "items", headers=headers)
    assert seen == [expected]


@pytest.mark.parametrize("client", [ForgeClient, AsyncForgeClient])
@pytest.mark.parametrize("token", ["", "token value", "private\n", "é", "Bearer value", "a" * 8193, False])
def test_bad_bearer_rejected_at_construction(client, token):
    with pytest.raises(ValueError, match="bearer_token"):
        client(BASE, bearer_token=token)


def test_cluster_credentials_are_exclusive_and_redacted():
    assert "private" not in repr(ForgeEndpoint("demo", BASE, api_key="private"))
    assert "private" not in repr(ForgeEndpoint("demo", BASE, bearer_token="private"))
    for cls, args in [(ForgeClient, (BASE,)), (AsyncForgeClient, (BASE,)), (ForgeEndpoint, ("demo", BASE))]:
        with pytest.raises(ValueError, match="api_key"):
            cls(*args, api_key="key", bearer_token="token")


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_default_cluster_clients_keep_credentials_on_their_own_origin(monkeypatch, asynchronous):
    seen = []

    def capture(self, request):
        seen.append((request.url.host, request.headers.get("Authorization"), request.headers.get("X-API-Key")))
        return httpx.Response(200, json={})

    async def capture_async(self, request):
        return capture(self, request)

    endpoints = [
        ForgeEndpoint("one", "https://one.test", bearer_token="one-token"),
        ForgeEndpoint("two", "https://two.test", api_key="two-key"),
    ]
    if asynchronous:
        monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", capture_async)
        async with AsyncForgeCluster(endpoints) as cluster:
            await cluster.request("GET", "items")
            await cluster.request("GET", "items")
    else:
        monkeypatch.setattr(httpx.HTTPTransport, "handle_request", capture)
        with ForgeCluster(endpoints) as cluster:
            cluster.request("GET", "items")
            cluster.request("GET", "items")
    assert seen == [("one.test", "Bearer one-token", None), ("two.test", None, "two-key")]
