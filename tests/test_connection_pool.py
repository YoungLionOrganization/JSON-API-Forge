import asyncio
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from time import monotonic

import httpx
import pytest

import json_api_forge as sdk


@pytest.fixture
def local_server():
    started, release = Event(), Event()
    requests = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            requests.append((self.path, self.client_address))
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            if self.path == "/hold":
                self.wfile.write(b"{")
                started.set()
                release.wait(10)
                try:
                    self.wfile.write(b"}")
                except OSError:
                    pass  # Cancellation can close the socket before the final byte.
            else:
                self.wfile.write(b"{}")

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, args=(0.02,))
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", started, release, requests
        finally:
            release.set()
            server.shutdown()
            worker.join()


@pytest.mark.parametrize(
    "config",
    [
        {"max_connections": 0},
        {"max_connections": True},
        {"max_connections": 1.5},
        {"max_keepalive_connections": -1},
        {"max_keepalive_connections": False},
        {"max_connections": 1, "max_keepalive_connections": 2},
        {"pool_timeout": True},
        {"pool_timeout": 0},
        {"pool_timeout": float("inf")},
        {"pool_timeout": float("nan")},
    ],
)
def test_invalid_pool_settings(config):
    with pytest.raises(ValueError):
        sdk.TransportOptions(**config)


@pytest.mark.parametrize("client", [sdk.ForgeClient, sdk.AsyncForgeClient])
def test_custom_transport_owns_its_pool(client):
    with pytest.raises(ValueError, match="transport"):
        client("https://forge.test", transport=httpx.MockTransport(lambda r: None), transport_options=sdk.TransportOptions())


def test_sync_pool_wait_and_keepalive(local_server):
    url, started, release, requests = local_server
    options = sdk.TransportOptions(max_connections=1, max_keepalive_connections=1, pool_timeout=0.1)
    with sdk.ForgeClient(url, allow_insecure_http=True, transport_options=options) as client, ThreadPoolExecutor(max_workers=1) as executor:
        first = executor.submit(client.request, "GET", "hold")
        try:
            assert started.wait(5)
            before = monotonic()
            with pytest.raises(sdk.ForgeTransportError) as error:
                client.health()
            assert isinstance(error.value.__cause__, httpx.PoolTimeout)
            assert 0.05 <= monotonic() - before < 5
            assert len(requests) == 1
        finally:
            release.set()
        assert first.result(timeout=5).data == {}
        assert client.health().data == {}
        assert requests[0][1] == requests[1][1]


async def test_async_pool_cancellation_releases_slot(local_server):
    url, started, release, requests = local_server
    options = sdk.TransportOptions(max_connections=1, max_keepalive_connections=0, pool_timeout=0.1)
    async with sdk.AsyncForgeClient(url, allow_insecure_http=True, transport_options=options) as client:
        first = asyncio.create_task(client.request("GET", "hold"))
        try:
            assert await asyncio.to_thread(started.wait, 5)
            before = monotonic()
            with pytest.raises(sdk.ForgeTransportError) as error:
                await client.health()
            assert isinstance(error.value.__cause__, httpx.PoolTimeout)
            assert 0.05 <= monotonic() - before < 5
            assert len(requests) == 1
        finally:
            first.cancel()
            await asyncio.gather(first, return_exceptions=True)
            release.set()
        assert first.cancelled()
        assert (await client.health()).data == {}
        assert (await client.health()).data == {}
        assert requests[1][1] != requests[2][1]


@pytest.mark.parametrize("client", [sdk.EditorControlPlaneClient, sdk.AsyncEditorControlPlaneClient])
def test_control_client_checks_transport_options(client):
    with pytest.raises(TypeError, match="transport_options"):
        client("https://forge.test", transport_options={})


def test_implicit_idle_limit_is_clamped():
    assert sdk.TransportOptions(max_connections=2).max_keepalive_connections == 2
    assert sdk.TransportOptions().max_keepalive_connections == 20
