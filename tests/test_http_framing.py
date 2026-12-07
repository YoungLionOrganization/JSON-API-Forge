from __future__ import annotations

import pytest

from framework.protection import RequestBodyLimitMiddleware


async def invoke(headers, *, limit=32, version="1.1", body=b""):
    sent = []
    called = False

    async def app(scope, receive, send):
        nonlocal called
        called = True
        await receive()
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        sent.append(message)

    middleware = RequestBodyLimitMiddleware(app, lambda path: limit)
    await middleware({"type": "http", "path": "/", "http_version": version, "headers": headers}, receive, send)
    return sent[0]["status"], called


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "headers",
    [
        [(b"content-length", b"2"), (b"Content-Length", b"2")],
        [(b"content-length", b"2"), (b"content-length", b"3")],
        [(b"content-length", b"2, 2")],
        [(b"content-length", b"-1")],
        [(b"content-length", b"+1")],
        [(b"content-length", b"")],
        [(b"content-length", b"9" * 100)],
        [(b"content-length", b"2"), (b"transfer-encoding", b"chunked")],
        [(b"transfer-encoding", b"chunked"), (b"transfer-encoding", b"chunked")],
        [(b"transfer-encoding", b"gzip, chunked")],
        [(b"transfer-encoding", b"")],
    ],
)
@pytest.mark.parametrize("limit", [None, 32])
async def test_ambiguous_framing_is_rejected_before_dispatch(headers, limit):
    assert await invoke(headers, limit=limit) == (400, False)


@pytest.mark.asyncio
async def test_supported_framing_and_body_limit():
    assert await invoke([(b"content-length", b"2")], body=b"ab") == (200, True)
    assert await invoke([(b"content-length", b"33")]) == (413, False)
    assert await invoke([(b"transfer-encoding", b"chunked")], body=b"ab") == (200, True)
    assert await invoke([(b"transfer-encoding", b"chunked")], version="2") == (400, False)
    assert await invoke([], body=b"x" * 33) == (413, True)
    assert await invoke([]) == (200, True)
