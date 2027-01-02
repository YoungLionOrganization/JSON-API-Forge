from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import json
import math
import re
import ssl
import time
import unicodedata
import uuid
from collections.abc import AsyncGenerator, AsyncIterator, Callable, Generator, Iterator, Mapping, Sequence
from contextlib import AsyncExitStack, ExitStack, aclosing, asynccontextmanager, closing, contextmanager
from copy import deepcopy
from typing import Any, Literal
from urllib.parse import quote, unquote, urlsplit

import httpx

from ._deadline import ClusterBudget, Deadline
from ._io import run_io, wait_owned
from .errors import (
    ForgeDeadlineExceeded,
    ForgeDuplicateJSONMemberError,
    ForgeHTTPError,
    ForgeIntegrityError,
    ForgeResponseTooLarge,
    ForgeTransportError,
    safe_error_text,
)
from .models import ForgePage, ForgeResponse, JsonObject, RequestAttempt
from .options import RetryPolicy, TransportOptions
from .pagination import Pagination, batch_payload

_OMITTED = object()
_JSON_ACCEPT = "application/json"
_HEADER_NAME = re.compile(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+\Z")
_REQUEST_ID = re.compile(r"[A-Za-z0-9._:-]{1,64}\Z")


def _transient_transport_error(error: BaseException | None) -> bool:
    if not isinstance(error, (httpx.TimeoutException, httpx.ConnectError, httpx.ReadError, httpx.WriteError)):
        return False
    # HTTPX wraps TLS errors in ConnectError. Avoid message matching and
    # fail closed on cyclic or excessively long third-party exception chains.
    for _ in range(16):
        if isinstance(error, ssl.SSLError):
            return False
        error = error.__cause__ or error.__context__
        if error is None:
            return True
    return False


def _controls(value: str) -> bool:
    return any(unicodedata.category(char) in {"Cc", "Cf"} for char in value)


def _path_parts(path: str) -> list[str]:
    if not path.strip("/"):
        return []
    parts = path.strip("/").split("/")
    for index, part in enumerate(parts):
        for _ in range(8):
            if not part or part in {".", ".."} or any(char in part for char in "/\\?#:") or _controls(part):
                raise ValueError("URL path contains traversal or an unsafe segment")
            if "%" not in part:
                break
            if re.search(r"%(?![0-9a-fA-F]{2})", part):
                raise ValueError("URL path has malformed percent encoding")
            part = unquote(part, errors="strict")
        else:
            raise ValueError("URL path is too deeply encoded")
        parts[index] = part
    return parts


def _notify(observer: Callable[[RequestAttempt], None] | None, event: RequestAttempt) -> None:
    if observer is None:
        return
    try:
        observer(event)
    except Exception:
        # Observability must not change application request semantics.
        return


def _base_url(value: str, *, allow_insecure_http: bool) -> str:
    if not isinstance(value, str) or len(value) > 8192 or value != value.strip() or _controls(value):
        raise ValueError("base_url is too long or contains whitespace/control characters")
    parsed = urlsplit(value)
    host = parsed.hostname or ""
    if not host or parsed.port == 0:
        raise ValueError("base_url must contain a valid host and port")
    try:
        loopback = host.lower() == "localhost" or ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host.lower() == "localhost"
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password or "\\" in value or "\0" in value:
        raise ValueError("base_url must be an absolute HTTP(S) URL without embedded credentials")
    if parsed.scheme == "http" and not (allow_insecure_http and loopback):
        raise ValueError("plain HTTP requires allow_insecure_http=True and a loopback host")
    if parsed.query or parsed.fragment:
        raise ValueError("base_url must not contain a query or fragment")
    path = "/".join(quote(part, safe="-._~") for part in _path_parts(parsed.path))
    return f"{parsed.scheme}://{parsed.netloc}/" + (path + "/" if path else "")


def _relative_path(value: str) -> str:
    if not isinstance(value, str) or len(value) > 8192 or value != value.strip() or _controls(value):
        raise ValueError("request path is too long or contains whitespace/control characters")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith("//") or "\\" in value or "\0" in value:
        raise ValueError("request path must be relative to the configured Forge server")
    if parsed.fragment:
        raise ValueError("request path must not contain a fragment")
    normalized = "/".join(quote(part, safe="-._~") for part in _path_parts(parsed.path))
    return normalized + (f"?{parsed.query}" if parsed.query else "")


def _segment(value: str) -> str:
    if (
        not isinstance(value, str)
        or not value
        or len(value) > 2048
        or value in {".", ".."}
        or _controls(value)
        or any(ch in value for ch in "/\\")
    ):
        raise ValueError("path segment is empty or unsafe")
    return quote(value, safe="-._~")


def _route(value: str) -> str:
    parts = value.split("/")
    if not parts or any(not part for part in parts):
        raise ValueError("route must contain non-empty path segments")
    return "/".join(_segment(part) for part in parts)


def _operation_snapshot(method: str, path: str, key: str | None, body: Any, enabled: bool) -> Any:
    if enabled is False:
        return body
    if enabled is not True or method != "POST" or path.endswith("/_batch") or not re.fullmatch(r"api/[^/]+/v1/rpc/[^/?]+", path):
        raise ValueError("retry_idempotent_operation requires a POST to a Forge RPC")
    if not isinstance(key, str) or len(key) > 200 or not key.strip() or key != key.strip():
        raise ValueError("retry_idempotent_operation requires an idempotency_key")
    if not isinstance(body, dict):
        raise ValueError("retry_idempotent_operation requires a JSON object")
    return deepcopy(body)


def _validate_credentials(api_key: str | None, bearer_token: str | None) -> None:
    if api_key is not None and bearer_token is not None:
        raise ValueError("api_key and bearer_token are mutually exclusive")
    if api_key is not None and (
        not isinstance(api_key, str)
        or not api_key
        or len(api_key) > 4096
        or not api_key.isascii()
        or _controls(api_key)
        or any(ch.isspace() for ch in api_key)
    ):
        raise ValueError("api_key must be a non-empty ASCII value of at most 4096 characters without whitespace or controls")
    if bearer_token is not None and (
        not isinstance(bearer_token, str) or len(bearer_token) > 8192 or not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", bearer_token)
    ):
        raise ValueError("bearer_token must be a single token of at most 8192 characters")


def _headers(
    api_key: str | None,
    request_id: str | None,
    idempotency_key: str | None,
    extra: Mapping[str, str] | None,
    *,
    bearer_token: str | None = None,
) -> dict[str, str]:
    _validate_credentials(api_key, bearer_token)
    if request_id is not None and (not isinstance(request_id, str) or not _REQUEST_ID.fullmatch(request_id)):
        raise ValueError("request_id must be a safe identifier of 1 to 64 characters")
    values = {"Accept": _JSON_ACCEPT, "Accept-Encoding": "identity", "X-Request-ID": request_id or str(uuid.uuid4())}
    if api_key:
        values["X-API-Key"] = api_key
    elif bearer_token is not None:
        values["Authorization"] = f"Bearer {bearer_token}"
    has_credential = api_key is not None or bearer_token is not None
    if idempotency_key:
        if not isinstance(idempotency_key, str) or len(idempotency_key) > 256 or _controls(idempotency_key):
            raise ValueError("idempotency_key is too long or contains control characters")
        values["Idempotency-Key"] = idempotency_key
    for name, value in (extra or {}).items():
        if (
            not isinstance(name, str)
            or not _HEADER_NAME.fullmatch(name)
            or not isinstance(value, str)
            or len(value) > 8192
            or _controls(value)
        ):
            raise ValueError("header names and values must be valid bounded HTTP fields")
        normalized = name.lower()
        if normalized in {"authorization", "x-forge-setup-token"}:
            if has_credential:
                raise ValueError("Only one request credential is permitted")
            if normalized == "authorization":
                scheme, _, token = value.partition(" ")
                if scheme.lower() != "bearer":
                    raise ValueError("Only Bearer authorization is supported")
                _validate_credentials(None, token)
            has_credential = True
        if normalized in {
            "cookie",
            "proxy-authorization",
            "host",
            "connection",
            "content-length",
            "transfer-encoding",
            "accept-encoding",
            "x-request-id",
            "x-api-key",
            "idempotency-key",
        }:
            raise ValueError("extra headers cannot replace transport, identity, or credential headers")
        values[name] = value
    return values


def _request_parts(body: Any, files: Mapping[str, Any] | None, headers: dict[str, str]) -> dict[str, Any]:
    if body is _OMITTED:
        return {"files": files, "headers": headers}
    if body is None:
        # HTTPX treats json=None as an absent payload.
        if not any(name.lower() == "content-type" for name in headers):
            headers["Content-Type"] = _JSON_ACCEPT
        return {"content": b"null", "headers": headers}
    return {"json": body, "headers": headers}


def _reject_json_constant(value: str) -> Any:
    raise ValueError(f"Invalid JSON number constant: {value}")


def _finite_json_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("JSON number exceeds the supported finite float range")
    return result


class _DuplicateJSONMember(ValueError):
    pass


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateJSONMember("Duplicate JSON object member")
        result[key] = value
    return result


def _decode_response(response: httpx.Response, content: bytes, *, expect_json: bool) -> ForgeResponse[Any]:
    detail: Any
    valid_json = True
    duplicate_member = False
    try:
        decoded = (
            json.loads(content, parse_constant=_reject_json_constant, parse_float=_finite_json_float, object_pairs_hook=_unique_json_object)
            if content
            else None
        )
    except _DuplicateJSONMember:
        decoded = None
        valid_json = False
        duplicate_member = True
    except (ValueError, RecursionError):
        # ValueError also covers the interpreter's bounded integer conversion,
        # UnicodeDecodeError and JSONDecodeError; keep these HTTP failures observable.
        decoded = None
        valid_json = False
    if response.is_redirect:
        raise ForgeHTTPError(
            response.status_code,
            "Redirects are disabled to keep credentials on the configured origin",
            response.headers.get("X-Request-ID"),
            response.headers.get("Retry-After"),
        )
    if duplicate_member and (expect_json or response.is_error):
        raise ForgeDuplicateJSONMemberError(
            response.status_code,
            "Server returned duplicate JSON object members",
            response.headers.get("X-Request-ID"),
            response.headers.get("Retry-After"),
        )
    if response.is_error:
        if isinstance(decoded, dict) and "detail" in decoded:
            detail = decoded["detail"]
        elif decoded is not None:
            detail = decoded
        else:
            detail = content.decode("utf-8", errors="replace")[:2048] or response.reason_phrase
        raise ForgeHTTPError(
            response.status_code,
            detail,
            response.headers.get("X-Request-ID"),
            response.headers.get("Retry-After"),
        )
    if expect_json and not valid_json and content:
        raise ForgeHTTPError(response.status_code, "Server returned non-JSON content", response.headers.get("X-Request-ID"))
    data = decoded if expect_json else content
    return ForgeResponse(
        data=data,
        status_code=response.status_code,
        request_id=response.headers.get("X-Request-ID"),
        idempotent_replay=response.headers.get("X-Forge-Idempotent-Replay", "").lower() == "true",
        cache_status=response.headers.get("X-Forge-Cache"),
    )


def _require_identity_encoding(response: httpx.Response) -> None:
    # httpx decodes before iter_bytes yields; checking decoded chunks alone
    # cannot bound a malicious compressed stream's intermediate allocation.
    if response.headers.get("Content-Encoding", "identity").strip().lower() not in {"", "identity"}:
        raise ForgeHTTPError(
            response.status_code, "Server ignored the required identity content encoding", response.headers.get("X-Request-ID")
        )


_DEFAULT_RESPONSE_CEILING = 64 * 1024 * 1024
_ABSOLUTE_RESPONSE_CEILING = 1024 * 1024 * 1024


def _validate_response_budget(value: int, ceiling: int, *, name: str = "max_response_bytes") -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an integer number of bytes")
    if not 1024 <= value <= ceiling:
        raise ValueError(f"{name} must be between 1024 and {ceiling} bytes")
    return value


def _bounded_content(response: httpx.Response, max_response_bytes: int, deadline: Deadline) -> bytes:
    deadline.remaining()
    _require_identity_encoding(response)
    raw_length = response.headers.get("Content-Length")
    if raw_length:
        try:
            if int(raw_length) > max_response_bytes:
                raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={max_response_bytes}")
        except ValueError:
            pass
    chunks = bytearray()
    total = 0
    for chunk in response.iter_bytes():
        deadline.remaining()
        total += len(chunk)
        if total > max_response_bytes:
            raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={max_response_bytes}")
        chunks.extend(chunk)
    return bytes(chunks)


async def _bounded_content_async(response: httpx.Response, max_response_bytes: int, deadline: Deadline) -> bytes:
    deadline.remaining()
    _require_identity_encoding(response)
    raw_length = response.headers.get("Content-Length")
    if raw_length:
        try:
            if int(raw_length) > max_response_bytes:
                raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={max_response_bytes}")
        except ValueError:
            pass
    chunks = bytearray()
    total = 0
    async for chunk in response.aiter_bytes():
        deadline.remaining()
        total += len(chunk)
        if total > max_response_bytes:
            raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={max_response_bytes}")
        chunks.extend(chunk)
    return bytes(chunks)


class _Download:
    """A single pass over an identity-encoded response, without retaining previous chunks."""

    def __init__(self, limit: int, expected_sha256: str | None, expected_size: int | None, deadline: Deadline):
        if expected_sha256 is not None and (not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256)):
            raise ValueError("expected_sha256 must contain 64 hexadecimal characters")
        if expected_size is not None:
            if type(expected_size) is not int or expected_size < 0:
                raise ValueError("expected_size must be a non-negative integer")
            if expected_size > limit:
                raise ForgeResponseTooLarge(f"Expected size exceeds max_response_bytes={limit}")
        self.limit = limit
        self.expected = expected_sha256.lower() if expected_sha256 else None
        self.digest = hashlib.sha256() if self.expected else None
        self.deadline = deadline
        self.size = 0
        self.length = expected_size

    def check(self, response: httpx.Response) -> None:
        self.deadline.remaining()
        _require_identity_encoding(response)
        if not response.is_success:
            raise ForgeHTTPError(
                response.status_code, response.reason_phrase, response.headers.get("X-Request-ID"), response.headers.get("Retry-After")
            )
        length = response.headers.get("Content-Length")
        if length is not None:
            if not re.fullmatch(r"[0-9]{1,20}", length):
                raise ForgeIntegrityError("Invalid response length")
            declared = int(length)
            if declared > self.limit:
                raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={self.limit}")
            if self.length is not None and declared != self.length:
                raise ForgeIntegrityError("Response length mismatch")
            self.length = declared

    def accept(self, chunk: bytes) -> bytes:
        self.deadline.remaining()
        self.size += len(chunk)
        if self.size > self.limit:
            raise ForgeResponseTooLarge(f"Response exceeds max_response_bytes={self.limit}")
        if self.length is not None and self.size > self.length:
            raise ForgeIntegrityError("Response length mismatch")
        if self.digest is not None:
            self.digest.update(chunk)
        return chunk

    def finish(self) -> None:
        self.deadline.remaining()
        if self.length is not None and self.length != self.size:
            raise ForgeIntegrityError("Response length mismatch")
        if self.digest is not None and self.digest.hexdigest() != self.expected:
            raise ForgeIntegrityError("Response SHA-256 mismatch")

    def chunks(self, response: httpx.Response) -> Generator[bytes, None, None]:
        try:
            for chunk in response.iter_bytes():
                yield self.accept(chunk)
        except (httpx.HTTPError, ssl.SSLError) as exc:
            raise ForgeTransportError(safe_error_text(exc)) from exc
        self.finish()

    async def async_chunks(self, response: httpx.Response) -> AsyncGenerator[bytes, None]:
        iterator = response.aiter_bytes()
        while True:
            try:
                remaining = self.deadline.remaining()
                chunk = await anext(iterator) if remaining is None else await asyncio.wait_for(anext(iterator), remaining)
            except StopAsyncIteration:
                break
            except asyncio.TimeoutError as exc:
                raise ForgeDeadlineExceeded("Request deadline expired") from exc
            except (httpx.HTTPError, ssl.SSLError) as exc:
                raise ForgeTransportError(safe_error_text(exc)) from exc
            yield self.accept(chunk)
        self.finish()


class _AsyncFileStream(httpx.AsyncByteStream):
    """Keep httpx multipart's synchronous file reads off the event loop."""

    def __init__(self, stream: httpx.SyncByteStream):
        self._chunks = iter(stream)

    async def __aiter__(self) -> AsyncIterator[bytes]:
        while True:
            chunk = await run_io(next, self._chunks, None)
            if chunk is None:
                break
            yield chunk


class _OwnedResponseStream(httpx.AsyncByteStream):
    """Finish releasing the HTTP connection even when cancellation repeats."""

    def __init__(self, stream: httpx.AsyncByteStream):
        self._stream = stream

    async def __aiter__(self) -> AsyncIterator[bytes]:
        async for chunk in self._stream:
            yield chunk

    async def aclose(self) -> None:
        # httpx marks a Response closed before awaiting the underlying stream.
        # Shield here, including its automatic close at the end of body reads;
        # a later Response.aclose() cannot resume an interrupted first close.
        await wait_owned(asyncio.create_task(self._stream.aclose()))


@asynccontextmanager
async def _stream_async(client: httpx.AsyncClient, method: str, path: str, **kwargs: Any) -> AsyncIterator[httpx.Response]:
    if kwargs.get("files") is None:
        async with client.stream(method, path, **kwargs) as response:
            response.stream = _OwnedResponseStream(response.stream)
            yield response
        return
    # Request assembly also seeks/fstats files to compute Content-Length.
    request = await run_io(client.build_request, method, path, **kwargs)
    request.stream = _AsyncFileStream(request.stream)
    response = await client.send(request, stream=True)
    response.stream = _OwnedResponseStream(response.stream)
    try:
        yield response
    finally:
        await response.aclose()


def _pool_limits(options: TransportOptions | None, transport: httpx.BaseTransport | httpx.AsyncBaseTransport | None) -> httpx.Limits:
    if options is None:
        options = TransportOptions()
    elif not isinstance(options, TransportOptions):
        raise TypeError("transport_options must be TransportOptions")
    elif transport is not None:
        raise ValueError("A custom transport owns its pool and cannot be combined with transport_options")
    return httpx.Limits(max_connections=options.max_connections, max_keepalive_connections=options.max_keepalive_connections)


def _tls_verification(base_url: str, options: TransportOptions | None) -> ssl.SSLContext | bool:
    if options is None or (options.ca_file is None and options.client_cert_file is None):
        return True
    if not base_url.startswith("https://"):
        raise ValueError("TLS file options require HTTPS")
    if options.ca_file is not None:
        context = ssl.create_default_context(cafile=options.ca_file)
    else:
        context = httpx.create_ssl_context(trust_env=False)
    if options.client_cert_file is not None:
        # Supplying a password avoids interactive prompts for encrypted keys.
        context.load_cert_chain(options.client_cert_file, options.client_key_file, password=b"")
    return context


def _attempt_timeout(timeout: float, pool_timeout: float | None) -> httpx.Timeout:
    return httpx.Timeout(timeout, pool=timeout if pool_timeout is None else min(timeout, pool_timeout))


class ForgeClient:
    """Synchronous, bounded client for one JSON API Forge server."""

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        bearer_token: str | None = None,
        timeout: float = 10.0,
        max_response_bytes: int = 8 * 1024 * 1024,
        max_response_bytes_ceiling: int = _DEFAULT_RESPONSE_CEILING,
        allow_insecure_http: bool = False,
        transport: httpx.BaseTransport | None = None,
        transport_options: TransportOptions | None = None,
        retry_policy: RetryPolicy | None = None,
        observer: Callable[[RequestAttempt], None] | None = None,
    ):
        _validate_credentials(api_key, bearer_token)
        if not math.isfinite(timeout) or not 0 < timeout <= 900:
            raise ValueError("timeout must be finite and between 0 and 900 seconds")
        self._max_response_bytes_ceiling = _validate_response_budget(
            max_response_bytes_ceiling, _ABSOLUTE_RESPONSE_CEILING, name="max_response_bytes_ceiling"
        )
        self.max_response_bytes = _validate_response_budget(max_response_bytes, self._max_response_bytes_ceiling)
        self.api_key = api_key
        self.bearer_token = bearer_token
        url = _base_url(base_url, allow_insecure_http=allow_insecure_http)
        limits = _pool_limits(transport_options, transport)
        self._pool_timeout = transport_options.pool_timeout if transport_options is not None else None
        self._timeout = timeout
        self.retry_policy = retry_policy
        self.observer = observer
        self._client = httpx.Client(
            base_url=url,
            verify=_tls_verification(url, transport_options),
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
            transport=transport,
            limits=limits,
        )

    @contextmanager
    def stream_bytes(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        request_id: str | None = None,
        max_response_bytes: int | None = None,
        expected_sha256: str | None = None,
        expected_size: int | None = None,
    ) -> Iterator[ForgeResponse[Iterator[bytes]]]:
        """Stream one GET. Consume the iterator to EOF to verify length and optional SHA-256."""
        limit = _validate_response_budget(
            self.max_response_bytes if max_response_bytes is None else max_response_bytes, self._max_response_bytes_ceiling
        )
        deadline = Deadline(self.retry_policy.total_timeout if self.retry_policy else None)
        download = _Download(limit, expected_sha256, expected_size, deadline)
        path = _relative_path(path)
        fields = _headers(self.api_key, request_id, None, headers, bearer_token=self.bearer_token)
        remaining = deadline.remaining()
        timeout = self._timeout if remaining is None else min(self._timeout, remaining)
        self._client.cookies.clear()
        try:
            with ExitStack() as stack:
                try:
                    response = stack.enter_context(
                        self._client.stream(
                            "GET", path, params=params, headers=fields, timeout=_attempt_timeout(timeout, self._pool_timeout)
                        )
                    )
                except (httpx.HTTPError, ssl.SSLError) as exc:
                    raise ForgeTransportError(safe_error_text(exc)) from exc
                download.check(response)
                with closing(download.chunks(response)) as chunks:
                    yield ForgeResponse(
                        chunks,
                        response.status_code,
                        response.headers.get("X-Request-ID"),
                        cache_status=response.headers.get("X-Forge-Cache"),
                    )
        finally:
            self._client.cookies.clear()

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = _OMITTED,
        files: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        request_id: str | None = None,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
        expect_json: bool = True,
        max_response_bytes: int | None = None,
        _budget: ClusterBudget | None = None,
    ) -> ForgeResponse[Any]:
        total_timeout = self.retry_policy.total_timeout if self.retry_policy else None
        deadline = Deadline(total_timeout) if _budget is None else _budget.endpoint_deadline(total_timeout)
        normalized_method = method.upper()
        if not _HEADER_NAME.fullmatch(normalized_method):
            raise ValueError("method must be an HTTP token")
        normalized_path = _relative_path(path)
        observed_path = normalized_path.split("?", 1)[0]
        if json_body is not _OMITTED and files is not None:
            raise ValueError("json_body and files cannot be sent together")
        response_limit = _validate_response_budget(
            self.max_response_bytes if max_response_bytes is None else max_response_bytes, self._max_response_bytes_ceiling
        )
        effective_request_id = request_id or str(uuid.uuid4())
        json_body = _operation_snapshot(normalized_method, normalized_path, idempotency_key, json_body, retry_idempotent_operation)
        if retry_idempotent_operation:
            params = deepcopy(params)
            headers = dict(headers) if headers is not None else None
        attempt = 0
        while True:
            attempt += 1
            started = time.monotonic()
            remaining = deadline.remaining()
            timeout = self._timeout if remaining is None else min(self._timeout, remaining)
            try:
                self._client.cookies.clear()
                try:
                    with self._client.stream(
                        normalized_method,
                        normalized_path,
                        timeout=_attempt_timeout(timeout, self._pool_timeout),
                        params=params,
                        **_request_parts(
                            json_body,
                            files,
                            _headers(self.api_key, effective_request_id, idempotency_key, headers, bearer_token=self.bearer_token),
                        ),
                    ) as response:
                        content = _bounded_content(response, response_limit, deadline)
                finally:
                    self._client.cookies.clear()
                result = _decode_response(response, content, expect_json=expect_json)
                deadline.remaining()
            except (ForgeResponseTooLarge, ForgeDeadlineExceeded) as exc:
                _notify(
                    self.observer,
                    RequestAttempt(normalized_method, observed_path, attempt, time.monotonic() - started, None, None, str(exc)),
                )
                raise
            except ForgeHTTPError as exc:
                _notify(
                    self.observer,
                    RequestAttempt(
                        normalized_method,
                        observed_path,
                        attempt,
                        time.monotonic() - started,
                        exc.status_code,
                        exc.request_id,
                        str(exc),
                    ),
                )
                policy = self.retry_policy
                if (
                    policy is None
                    or files is not None
                    or attempt >= policy.max_attempts
                    or isinstance(exc, ForgeDuplicateJSONMemberError)
                    or exc.status_code not in policy.retry_statuses
                    or not policy.permits(
                        normalized_method, idempotency_key=idempotency_key, retry_idempotent_operation=retry_idempotent_operation
                    )
                    or (_budget is not None and not _budget.reserve())
                ):
                    raise
                time.sleep(deadline.before_sleep(policy.delay(attempt, retry_after=exc.retry_after), exc))
                continue
            except (httpx.HTTPError, ssl.SSLError) as exc:
                wrapped = ForgeTransportError(safe_error_text(exc))
                _notify(
                    self.observer,
                    RequestAttempt(normalized_method, observed_path, attempt, time.monotonic() - started, None, None, str(wrapped)),
                )
                policy = self.retry_policy
                if (
                    policy is None
                    or files is not None
                    or attempt >= policy.max_attempts
                    or not _transient_transport_error(exc)
                    or not policy.permits(
                        normalized_method, idempotency_key=idempotency_key, retry_idempotent_operation=retry_idempotent_operation
                    )
                    or (_budget is not None and not _budget.reserve())
                ):
                    raise wrapped from exc
                time.sleep(deadline.before_sleep(policy.delay(attempt), wrapped))
                continue
            _notify(
                self.observer,
                RequestAttempt(
                    normalized_method,
                    observed_path,
                    attempt,
                    time.monotonic() - started,
                    result.status_code,
                    result.request_id,
                    None,
                ),
            )
            return result

    def health(self) -> ForgeResponse[JsonObject]:
        return self.request("GET", "health")

    def metadata(self, project: str) -> ForgeResponse[JsonObject]:
        return self.request("GET", f"api/{_segment(project)}/v1/meta")

    def list_items(self, project: str, resource: str, *, params: Mapping[str, Any] | None = None) -> ForgeResponse[JsonObject]:
        return self.request("GET", f"api/{_segment(project)}/v1/{_route(resource)}", params=params)

    def get_item(self, project: str, resource: str, item_id: str) -> ForgeResponse[JsonObject]:
        return self.request("GET", f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}")

    def create_item(self, project: str, resource: str, payload: Mapping[str, Any], *, idempotency_key: str | None = None):
        return self.request(
            "POST",
            f"api/{_segment(project)}/v1/{_route(resource)}",
            json_body=dict(payload),
            idempotency_key=idempotency_key,
        )

    def update_item(self, project: str, resource: str, item_id: str, payload: Mapping[str, Any], *, replace: bool = False):
        return self.request(
            "PUT" if replace else "PATCH",
            f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}",
            json_body=dict(payload),
        )

    def delete_item(self, project: str, resource: str, item_id: str):
        return self.request("DELETE", f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}")

    def call_operation(
        self,
        project: str,
        operation: str,
        payload: Mapping[str, Any],
        *,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
    ):
        return self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            retry_idempotent_operation=retry_idempotent_operation,
            json_body=dict(payload),
            idempotency_key=idempotency_key,
        )

    def iter_items(
        self,
        project: str,
        resource: str,
        *,
        params: Mapping[str, Any] | None = None,
        page_size: int = 100,
        max_items: int = 10_000,
        pagination: Literal["offset", "cursor"] = "offset",
        max_pages: int | None = None,
        traversal_timeout: float | None = None,
    ) -> Iterator[JsonObject]:
        pages = Pagination(params, page_size, max_items, pagination, max_pages=max_pages, traversal_timeout=traversal_timeout)
        while True:
            items, done = pages.consume(self.list_items(project, resource, params=pages.next_query()))
            yield from items
            if done:
                return

    def iter_pages(
        self,
        project: str,
        resource: str,
        *,
        params: Mapping[str, Any] | None = None,
        page_size: int = 100,
        max_items: int = 10_000,
        pagination: Literal["offset", "cursor"] = "offset",
        max_pages: int | None = None,
        traversal_timeout: float | None = None,
        checkpoint: str | None = None,
    ) -> Iterator[ForgePage]:
        pages = Pagination(params, page_size, max_items, pagination, max_pages=max_pages, traversal_timeout=traversal_timeout)
        pages.bind(str(self._client.base_url), project, resource, checkpoint)
        while True:
            items, done = pages.consume(self.list_items(project, resource, params=pages.next_query()))
            yield ForgePage(items, pages.checkpoint())
            del items
            if done:
                return

    def batch_create_items(self, project: str, resource: str, payloads: Sequence[Mapping[str, Any]]) -> ForgeResponse[JsonObject]:
        """Submit one atomic batch; POST is never automatically retried."""
        return self.request("POST", f"api/{_segment(project)}/v1/{_route(resource)}/_batch", json_body=batch_payload(payloads))

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> ForgeClient:
        return self

    def __exit__(self, *_args) -> None:
        self.close()


class AsyncForgeClient:
    """Asynchronous, bounded client for one JSON API Forge server."""

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        bearer_token: str | None = None,
        timeout: float = 10.0,
        max_response_bytes: int = 8 * 1024 * 1024,
        max_response_bytes_ceiling: int = _DEFAULT_RESPONSE_CEILING,
        allow_insecure_http: bool = False,
        transport: httpx.AsyncBaseTransport | None = None,
        transport_options: TransportOptions | None = None,
        retry_policy: RetryPolicy | None = None,
        observer: Callable[[RequestAttempt], None] | None = None,
    ):
        _validate_credentials(api_key, bearer_token)
        if not math.isfinite(timeout) or not 0 < timeout <= 900:
            raise ValueError("timeout must be finite and between 0 and 900 seconds")
        self._max_response_bytes_ceiling = _validate_response_budget(
            max_response_bytes_ceiling, _ABSOLUTE_RESPONSE_CEILING, name="max_response_bytes_ceiling"
        )
        self.max_response_bytes = _validate_response_budget(max_response_bytes, self._max_response_bytes_ceiling)
        self.api_key = api_key
        self.bearer_token = bearer_token
        url = _base_url(base_url, allow_insecure_http=allow_insecure_http)
        limits = _pool_limits(transport_options, transport)
        self._pool_timeout = transport_options.pool_timeout if transport_options is not None else None
        self._timeout = timeout
        self.retry_policy = retry_policy
        self.observer = observer
        self._client = httpx.AsyncClient(
            base_url=url,
            verify=_tls_verification(url, transport_options),
            timeout=timeout,
            follow_redirects=False,
            trust_env=False,
            transport=transport,
            limits=limits,
        )

    @asynccontextmanager
    async def stream_bytes(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        request_id: str | None = None,
        max_response_bytes: int | None = None,
        expected_sha256: str | None = None,
        expected_size: int | None = None,
    ) -> AsyncIterator[ForgeResponse[AsyncIterator[bytes]]]:
        """Stream one GET. Consume the iterator to EOF to verify length and optional SHA-256."""
        limit = _validate_response_budget(
            self.max_response_bytes if max_response_bytes is None else max_response_bytes, self._max_response_bytes_ceiling
        )
        deadline = Deadline(self.retry_policy.total_timeout if self.retry_policy else None)
        download = _Download(limit, expected_sha256, expected_size, deadline)
        path = _relative_path(path)
        fields = _headers(self.api_key, request_id, None, headers, bearer_token=self.bearer_token)
        remaining = deadline.remaining()
        timeout = self._timeout if remaining is None else min(self._timeout, remaining)
        self._client.cookies.clear()
        try:
            async with AsyncExitStack() as stack:
                try:
                    opening = stack.enter_async_context(
                        _stream_async(
                            self._client, "GET", path, params=params, headers=fields, timeout=_attempt_timeout(timeout, self._pool_timeout)
                        )
                    )
                    response = await opening if remaining is None else await asyncio.wait_for(opening, remaining)
                except asyncio.TimeoutError as exc:
                    raise ForgeDeadlineExceeded("Request deadline expired") from exc
                except (httpx.HTTPError, ssl.SSLError) as exc:
                    raise ForgeTransportError(safe_error_text(exc)) from exc
                download.check(response)
                async with aclosing(download.async_chunks(response)) as chunks:
                    yield ForgeResponse(
                        chunks,
                        response.status_code,
                        response.headers.get("X-Request-ID"),
                        cache_status=response.headers.get("X-Forge-Cache"),
                    )
        finally:
            self._client.cookies.clear()

    async def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = _OMITTED,
        files: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        request_id: str | None = None,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
        expect_json: bool = True,
        max_response_bytes: int | None = None,
        _budget: ClusterBudget | None = None,
    ) -> ForgeResponse[Any]:
        total_timeout = self.retry_policy.total_timeout if self.retry_policy else None
        deadline = Deadline(total_timeout) if _budget is None else _budget.endpoint_deadline(total_timeout)
        normalized_method = method.upper()
        if not _HEADER_NAME.fullmatch(normalized_method):
            raise ValueError("method must be an HTTP token")
        normalized_path = _relative_path(path)
        observed_path = normalized_path.split("?", 1)[0]
        if json_body is not _OMITTED and files is not None:
            raise ValueError("json_body and files cannot be sent together")
        response_limit = _validate_response_budget(
            self.max_response_bytes if max_response_bytes is None else max_response_bytes, self._max_response_bytes_ceiling
        )
        effective_request_id = request_id or str(uuid.uuid4())
        json_body = _operation_snapshot(normalized_method, normalized_path, idempotency_key, json_body, retry_idempotent_operation)
        if retry_idempotent_operation:
            params = deepcopy(params)
            headers = dict(headers) if headers is not None else None

        async def send(timeout: float) -> tuple[httpx.Response, bytes]:
            async with _stream_async(
                self._client,
                normalized_method,
                normalized_path,
                timeout=_attempt_timeout(timeout, self._pool_timeout),
                params=params,
                **_request_parts(
                    json_body, files, _headers(self.api_key, effective_request_id, idempotency_key, headers, bearer_token=self.bearer_token)
                ),
            ) as response:
                return response, await _bounded_content_async(response, response_limit, deadline)

        attempt = 0
        while True:
            attempt += 1
            started = time.monotonic()
            remaining = deadline.remaining()
            timeout = self._timeout if remaining is None else min(self._timeout, remaining)
            try:
                self._client.cookies.clear()
                try:
                    if remaining is None:
                        response, content = await send(timeout)
                    else:
                        try:
                            response, content = await asyncio.wait_for(send(timeout), remaining)
                        except asyncio.TimeoutError as exc:
                            raise ForgeDeadlineExceeded("Request deadline expired during transport") from (deadline.last_error or exc)
                finally:
                    self._client.cookies.clear()
                result = _decode_response(response, content, expect_json=expect_json)
                deadline.remaining()
            except (ForgeResponseTooLarge, ForgeDeadlineExceeded) as exc:
                _notify(
                    self.observer,
                    RequestAttempt(normalized_method, observed_path, attempt, time.monotonic() - started, None, None, str(exc)),
                )
                raise
            except ForgeHTTPError as exc:
                _notify(
                    self.observer,
                    RequestAttempt(
                        normalized_method,
                        observed_path,
                        attempt,
                        time.monotonic() - started,
                        exc.status_code,
                        exc.request_id,
                        str(exc),
                    ),
                )
                policy = self.retry_policy
                if (
                    policy is None
                    or files is not None
                    or attempt >= policy.max_attempts
                    or isinstance(exc, ForgeDuplicateJSONMemberError)
                    or exc.status_code not in policy.retry_statuses
                    or not policy.permits(
                        normalized_method, idempotency_key=idempotency_key, retry_idempotent_operation=retry_idempotent_operation
                    )
                    or (_budget is not None and not _budget.reserve())
                ):
                    raise
                await asyncio.sleep(deadline.before_sleep(policy.delay(attempt, retry_after=exc.retry_after), exc))
                continue
            except (httpx.HTTPError, ssl.SSLError) as exc:
                wrapped = ForgeTransportError(safe_error_text(exc))
                _notify(
                    self.observer,
                    RequestAttempt(normalized_method, observed_path, attempt, time.monotonic() - started, None, None, str(wrapped)),
                )
                policy = self.retry_policy
                if (
                    policy is None
                    or files is not None
                    or attempt >= policy.max_attempts
                    or not _transient_transport_error(exc)
                    or not policy.permits(
                        normalized_method, idempotency_key=idempotency_key, retry_idempotent_operation=retry_idempotent_operation
                    )
                    or (_budget is not None and not _budget.reserve())
                ):
                    raise wrapped from exc
                await asyncio.sleep(deadline.before_sleep(policy.delay(attempt), wrapped))
                continue
            _notify(
                self.observer,
                RequestAttempt(
                    normalized_method,
                    observed_path,
                    attempt,
                    time.monotonic() - started,
                    result.status_code,
                    result.request_id,
                    None,
                ),
            )
            return result

    async def health(self) -> ForgeResponse[JsonObject]:
        return await self.request("GET", "health")

    async def metadata(self, project: str) -> ForgeResponse[JsonObject]:
        return await self.request("GET", f"api/{_segment(project)}/v1/meta")

    async def list_items(self, project: str, resource: str, *, params: Mapping[str, Any] | None = None):
        return await self.request("GET", f"api/{_segment(project)}/v1/{_route(resource)}", params=params)

    async def get_item(self, project: str, resource: str, item_id: str):
        return await self.request("GET", f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}")

    async def create_item(self, project: str, resource: str, payload: Mapping[str, Any], *, idempotency_key: str | None = None):
        return await self.request(
            "POST",
            f"api/{_segment(project)}/v1/{_route(resource)}",
            json_body=dict(payload),
            idempotency_key=idempotency_key,
        )

    async def update_item(self, project: str, resource: str, item_id: str, payload: Mapping[str, Any], *, replace: bool = False):
        return await self.request(
            "PUT" if replace else "PATCH",
            f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}",
            json_body=dict(payload),
        )

    async def delete_item(self, project: str, resource: str, item_id: str):
        return await self.request("DELETE", f"api/{_segment(project)}/v1/{_route(resource)}/{_segment(item_id)}")

    async def call_operation(
        self,
        project: str,
        operation: str,
        payload: Mapping[str, Any],
        *,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
    ):
        return await self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            retry_idempotent_operation=retry_idempotent_operation,
            json_body=dict(payload),
            idempotency_key=idempotency_key,
        )

    async def iter_items(
        self,
        project: str,
        resource: str,
        *,
        params: Mapping[str, Any] | None = None,
        page_size: int = 100,
        max_items: int = 10_000,
        pagination: Literal["offset", "cursor"] = "offset",
        max_pages: int | None = None,
        traversal_timeout: float | None = None,
    ) -> AsyncIterator[JsonObject]:
        pages = Pagination(params, page_size, max_items, pagination, max_pages=max_pages, traversal_timeout=traversal_timeout)
        while True:
            items, done = pages.consume(await self.list_items(project, resource, params=pages.next_query()))
            for item in items:
                yield item
            if done:
                return

    async def iter_pages(
        self,
        project: str,
        resource: str,
        *,
        params: Mapping[str, Any] | None = None,
        page_size: int = 100,
        max_items: int = 10_000,
        pagination: Literal["offset", "cursor"] = "offset",
        max_pages: int | None = None,
        traversal_timeout: float | None = None,
        checkpoint: str | None = None,
    ) -> AsyncIterator[ForgePage]:
        pages = Pagination(params, page_size, max_items, pagination, max_pages=max_pages, traversal_timeout=traversal_timeout)
        pages.bind(str(self._client.base_url), project, resource, checkpoint)
        while True:
            items, done = pages.consume(await self.list_items(project, resource, params=pages.next_query()))
            yield ForgePage(items, pages.checkpoint())
            del items
            if done:
                return

    async def batch_create_items(self, project: str, resource: str, payloads: Sequence[Mapping[str, Any]]) -> ForgeResponse[JsonObject]:
        """Submit one atomic batch; POST is never automatically retried."""
        return await self.request("POST", f"api/{_segment(project)}/v1/{_route(resource)}/_batch", json_body=batch_payload(payloads))

    async def aclose(self) -> None:
        await wait_owned(asyncio.create_task(self._client.aclose()))

    async def __aenter__(self) -> AsyncForgeClient:
        return self

    async def __aexit__(self, *_args) -> None:
        await self.aclose()
