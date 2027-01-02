import asyncio
import hashlib
import tracemalloc
from contextlib import asynccontextmanager

import httpx
import pytest

import json_api_forge as sdk

CHUNK = 32 * 1024
COUNT = 256
SIZE = CHUNK * COUNT


class Source(httpx.SyncByteStream, httpx.AsyncByteStream):
    def __init__(self, count=COUNT):
        self.count = count
        self.reads = 0
        self.closed = 0

    def __iter__(self):
        for _ in range(self.count):
            self.reads += 1
            yield b"x" * CHUNK

    async def __aiter__(self):
        for chunk in self:
            yield chunk

    def close(self):
        self.closed += 1

    async def aclose(self):
        await asyncio.sleep(0)
        self.close()


@asynccontextmanager
async def stream(asynchronous, source, *, headers=None, status=200, **options):
    def handler(request):
        assert request.method == "GET" and request.headers["Accept-Encoding"] == "identity"
        assert request.headers["X-API-Key"] == "test-key"
        return httpx.Response(status, headers=headers, stream=source)

    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with sdk.AsyncForgeClient("https://forge.test", api_key="test-key", transport=transport) as client:
            async with client.stream_bytes("download", **options) as response:
                yield response
    else:
        with sdk.ForgeClient("https://forge.test", api_key="test-key", transport=transport) as client:
            with client.stream_bytes("download", **options) as response:
                yield response


async def consume(response, asynchronous):
    count = 0
    if asynchronous:
        async for chunk in response.data:
            count += len(chunk)
    else:
        for chunk in response.data:
            count += len(chunk)
    return count


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_large_response_is_incremental_and_verified(asynchronous):
    source = Source()
    expected = hashlib.sha256()
    for _ in range(COUNT):
        expected.update(b"x" * CHUNK)
    async with stream(asynchronous, source, expected_sha256=expected.hexdigest(), headers={"X-Request-ID": "trace"}) as response:
        assert response.request_id == "trace" and source.reads == 0
        tracing = tracemalloc.is_tracing()
        if not tracing:
            tracemalloc.start()
        try:
            initial = tracemalloc.get_traced_memory()[0]
            assert await consume(response, asynchronous) == SIZE
            if not tracing:
                assert tracemalloc.get_traced_memory()[1] - initial < SIZE // 2
        finally:
            if not tracing:
                tracemalloc.stop()
    assert source.closed == 1


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_byte_budget_and_digest_failures_close_stream(asynchronous):
    source = Source()
    with pytest.raises(sdk.ForgeResponseTooLarge):
        async with stream(asynchronous, source, max_response_bytes=CHUNK) as response:
            await consume(response, asynchronous)
    assert source.reads == 2 and source.closed == 1
    source = Source(1)
    with pytest.raises(sdk.ForgeIntegrityError):
        async with stream(asynchronous, source, expected_sha256="0" * 64) as response:
            await consume(response, asynchronous)
    assert source.reads == source.closed == 1


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_stream_rejects_invalid_metadata_and_closes_on_early_exit(asynchronous):
    for status, headers, error in [
        (302, {"Location": "https://other.test"}, sdk.ForgeHTTPError),
        (403, {}, sdk.ForgeHTTPError),
        (200, {"Content-Encoding": "gzip"}, sdk.ForgeHTTPError),
        (200, {"Content-Length": str(SIZE + 1)}, sdk.ForgeResponseTooLarge),
    ]:
        source = Source()
        with pytest.raises(error):
            async with stream(asynchronous, source, status=status, headers=headers):
                pytest.fail("invalid response was exposed to the caller")
        assert source.reads == 0 and source.closed == 1
    source = Source()
    async with stream(asynchronous, source) as response:
        chunk = await anext(response.data) if asynchronous else next(response.data)
        assert len(chunk) == CHUNK
    assert source.reads == source.closed == 1


async def test_cancelled_stream_closes_before_cancellation_returns():
    started = asyncio.Event()

    class Stalled(Source):
        async def __aiter__(self):
            yield b"first"
            started.set()
            await asyncio.Future()

    source = Stalled()

    async def read():
        async with stream(True, source) as response:
            await consume(response, True)

    task = asyncio.create_task(read())
    try:
        await asyncio.wait_for(started.wait(), 2)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert source.closed == 1
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_declared_length_and_sha256_validation(asynchronous):
    source = Source(1)
    with pytest.raises(sdk.ForgeIntegrityError, match="length"):
        async with stream(asynchronous, source, headers={"Content-Length": str(CHUNK + 1)}) as response:
            await consume(response, asynchronous)
    assert source.closed == 1
    for value in ["bad", True, "x" * 64, "0" * 65]:
        with pytest.raises(ValueError, match="expected_sha256"):
            async with stream(asynchronous, Source(), expected_sha256=value):
                pytest.fail("invalid checksum was accepted")


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_attachment_digest_checked_before_publication(tmp_path, asynchronous):
    target = tmp_path / "item"
    target.write_bytes(b"previous")
    sources = []

    def handler(request):
        assert request.url.path == "/__forge/editor/v1/attachments/item"
        assert request.headers["Authorization"] == "Bearer " + token
        sources.append(Source(2))
        return httpx.Response(200, stream=sources[-1])

    async def exercise(client):
        client.set_session_token(token)
        with pytest.raises(sdk.ForgeIntegrityError):
            response = client.download_attachment("item", target, expected_sha256="0" * 64)
            if asynchronous:
                await response
        assert target.read_bytes() == b"previous" and list(tmp_path.iterdir()) == [target]
        digest = hashlib.sha256(b"x" * (2 * CHUNK)).hexdigest()
        response = client.download_attachment("item", target, expected_sha256=digest)
        if asynchronous:
            response = await response
        assert response.data.read_bytes() == b"x" * (2 * CHUNK)
        assert all(source.closed == 1 for source in sources)

    token = "jfe_session_" + "A" * 48
    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with sdk.AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)
    else:
        with sdk.EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)


async def test_cancelled_attachment_read_removes_private_staging_file(tmp_path):
    target = tmp_path / "item"
    target.write_bytes(b"previous")
    started = asyncio.Event()

    class Stalled(Source):
        async def __aiter__(self):
            yield b"chunk"
            started.set()
            await asyncio.Future()

    source = Stalled()
    transport = httpx.MockTransport(lambda _: httpx.Response(200, stream=source))
    async with sdk.AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
        client.set_session_token("jfe_session_" + "A" * 48)
        task = asyncio.create_task(client.download_attachment("item", target))
        try:
            await asyncio.wait_for(started.wait(), 2)
            assert len(list(tmp_path.iterdir())) == 2
        finally:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
    assert source.closed == 1
    assert list(tmp_path.iterdir()) == [target]
    assert target.read_bytes() == b"previous"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("status,rotate", [(401, False), (401, True), (403, False), (206, False)])
async def test_attachment_stream_refuses_partial_or_denied_response(asynchronous, status, rotate):
    source = Source(1)

    def handler(request):
        if rotate:
            client.set_session_token("jfe_session_" + "B" * 48)
        return httpx.Response(status, stream=source)

    async def check():
        client.set_session_token("jfe_session_" + "A" * 48)
        with pytest.raises(sdk.ForgeHTTPError) as error:
            if asynchronous:
                async with client.stream_attachment("file"):
                    pytest.fail("unexpected response")
            else:
                with client.stream_attachment("file"):
                    pytest.fail("unexpected response")
        assert error.value.status_code == status
        assert isinstance(error.value, sdk.ForgeSessionExpired) == (status == 401)
        assert client.has_session == (rotate or status != 401)
        assert source.reads == 0 and source.closed == 1

    transport = httpx.MockTransport(handler)
    if asynchronous:
        async with sdk.AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await check()
    else:
        with sdk.EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await check()


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_trusted_size_is_checked_without_relying_on_content_length(tmp_path, asynchronous):
    target = tmp_path / "item"
    target.write_bytes(b"previous")
    sources = []

    def serve(request):
        sources.append(Source(1))
        headers = {"Content-Length": str(CHUNK)} if len(sources) == 3 else {}
        return httpx.Response(200, stream=sources[-1], headers=headers)

    async def exercise(client):
        client.set_session_token("jfe_session_" + "A" * 48)

        async def download(size):
            response = client.download_attachment("item", target, expected_size=size)
            return await response if asynchronous else response

        for size in (-1, True, "1", 1.5):
            with pytest.raises(ValueError):
                await download(size)
        with pytest.raises(sdk.ForgeResponseTooLarge):
            await download(client.max_attachment_bytes + 1)
        assert not sources
        for size in (CHUNK + 1, CHUNK - 1, 0):
            with pytest.raises(sdk.ForgeIntegrityError):
                await download(size)
            assert target.read_bytes() == b"previous" and list(tmp_path.iterdir()) == [target]
        assert (await download(CHUNK)).data.read_bytes() == b"x" * CHUNK
        assert len(sources) == 4 and all(source.closed == 1 for source in sources)

    transport = httpx.MockTransport(serve)
    if asynchronous:
        async with sdk.AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)
    else:
        with sdk.EditorControlPlaneClient("https://forge.test", transport=transport) as client:
            await exercise(client)
