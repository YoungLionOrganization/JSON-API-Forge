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
