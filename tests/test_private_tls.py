import ssl
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
import trustme

import json_api_forge as sdk


@contextmanager
def tls_server(ca, *, mutual):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ca.issue_cert("127.0.0.1").configure_cert(context)
    if mutual:
        ca.configure_trust(context)
        context.verify_mode = ssl.CERT_REQUIRED
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        thread = Thread(target=server.serve_forever, args=(0.02,))
        thread.start()
        try:
            yield f"https://127.0.0.1:{server.server_port}", requests
        finally:
            server.shutdown()
            thread.join(timeout=5)
            assert not thread.is_alive()


@pytest.mark.parametrize("async_mode", [False, True])
@pytest.mark.parametrize("mutual", [False, True])
async def test_custom_trust_and_mutual_tls(tmp_path, async_mode, mutual):
    ca = trustme.CA()
    ca.cert_pem.write_to_path(tmp_path / "ca.pem")
    unrelated = trustme.CA()
    unrelated.cert_pem.write_to_path(tmp_path / "unrelated.pem")
    identity = ca.issue_cert("client.test")
    identity.cert_chain_pems[0].write_to_path(tmp_path / "client.pem")
    identity.private_key_pem.write_to_path(tmp_path / "client.key")

    async def request(options):
        if async_mode:
            async with sdk.AsyncForgeClient(url, transport_options=options) as client:
                return await client.health()
        with sdk.ForgeClient(url, transport_options=options) as client:
            return client.health()

    with tls_server(ca, mutual=mutual) as (url, requests):
        for options in (None, sdk.TransportOptions(ca_file=tmp_path / "unrelated.pem")):
            with pytest.raises(sdk.ForgeTransportError):
                await request(options)
        options = sdk.TransportOptions(ca_file=tmp_path / "ca.pem")
        if mutual:
            with pytest.raises(sdk.ForgeTransportError):
                await request(options)
            options = sdk.TransportOptions(
                ca_file=tmp_path / "ca.pem", client_cert_file=tmp_path / "client.pem", client_key_file=tmp_path / "client.key"
            )
            assert str(tmp_path) not in repr(options)
            foreign = unrelated.issue_cert("other.test")
            foreign.cert_chain_pems[0].write_to_path(tmp_path / "other.pem")
            foreign.private_key_pem.write_to_path(tmp_path / "other.key")
            with pytest.raises(sdk.ForgeTransportError):
                await request(
                    sdk.TransportOptions(
                        ca_file=tmp_path / "ca.pem", client_cert_file=tmp_path / "other.pem", client_key_file=tmp_path / "other.key"
                    )
                )
        assert not requests
        assert (await request(options)).data == {}
        assert len(requests) == 1


@pytest.mark.parametrize("config", [{"ca_file": False}, {"ca_file": ""}, {"client_cert_file": "cert.pem"}, {"client_key_file": "priv.pem"}])
def test_invalid_trust_configuration(config):
    with pytest.raises(ValueError):
        sdk.TransportOptions(**config)


@pytest.mark.parametrize("client", [sdk.ForgeClient, sdk.AsyncForgeClient, sdk.EditorControlPlaneClient, sdk.AsyncEditorControlPlaneClient])
def test_private_trust_requires_https_before_loading_files(client):
    with pytest.raises(ValueError, match="HTTPS"):
        client("http://127.0.0.1", allow_insecure_http=True, transport_options=sdk.TransportOptions(ca_file="missing.pem"))


@pytest.mark.parametrize("async_mode", [False, True])
async def test_unwrapped_tls_alert_never_retries(async_mode):
    import httpx

    attempts = []

    def fail(request):
        attempts.append(request.method)
        raise ssl.SSLError("client certificate rejected")

    options = {"transport": httpx.MockTransport(fail), "retry_policy": sdk.RetryPolicy(max_attempts=2, backoff_seconds=0)}
    with pytest.raises(sdk.ForgeTransportError) as error:
        if async_mode:
            async with sdk.AsyncForgeClient("https://forge.test", **options) as client:
                await client.health()
        else:
            with sdk.ForgeClient("https://forge.test", **options) as client:
                client.health()
    assert isinstance(error.value.__cause__, ssl.SSLError)
    assert attempts == ["GET"]
