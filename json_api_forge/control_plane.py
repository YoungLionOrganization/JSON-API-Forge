from __future__ import annotations

import asyncio
import os
import re
import secrets
import stat
import tempfile
from collections.abc import AsyncIterator, Iterator, Mapping, Sequence
from contextlib import AsyncExitStack, ExitStack, asynccontextmanager, contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from threading import RLock
from typing import Any, BinaryIO
from urllib.parse import unquote, urlencode, urljoin, urlsplit, urlunsplit

import httpx

from ._io import run_io
from .client import (
    _DEFAULT_RESPONSE_CEILING,
    _OMITTED,
    AsyncForgeClient,
    ForgeClient,
    _base_url,
    _controls,
    _route,
    _segment,
    _validate_response_budget,
)
from .errors import (
    ForgeAttachmentCommittedOnCancel,
    ForgeAttachmentDurabilityError,
    ForgeDocumentConflict,
    ForgeHTTPError,
    ForgeSessionError,
    ForgeSessionExpired,
)
from .models import ForgeResponse, JsonObject
from .options import TransportOptions

_PREFIX = "__forge/editor/v1"
_USER_AGENT = "json-api-forge-control-plane/0.5.2"
_DEFAULT_ATTACHMENT_LIMIT = 25 * 1024 * 1024
_SESSION_TOKEN = re.compile(r"jfe_session_[A-Za-z0-9_-]{40,100}\Z")
_SESSION_ID = re.compile(r"[0-9]{20}-[a-f0-9]{64}")
_INVITATION_TOKEN = re.compile(r"jfi_[A-Za-z0-9_-]{40,80}\Z")
_CALL_TICKET = re.compile(r"jfc_[A-Za-z0-9_-]{40,80}\Z")
_CALL_CLIENT_PATH = re.compile(r"/?__forge/editor/v1/call-client/[A-Za-z0-9][A-Za-z0-9_-]{0,127}\Z")


def _credential(
    value: str,
    *,
    name: str,
    minimum: int = 1,
    maximum: int = 512,
    pattern: re.Pattern[str] | None = None,
) -> str:
    value = value.strip()
    if not minimum <= len(value) <= maximum or _controls(value) or any(character.isspace() for character in value):
        raise ValueError(f"{name} is outside its length or control-character policy")
    try:
        value.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError(f"{name} must be ASCII") from exc
    if pattern is not None and pattern.fullmatch(value) is None:
        raise ValueError(f"{name} does not use the expected format")
    return value


def _session_scope(user_id: str | None) -> JsonObject:
    if user_id is None:
        return {}
    if not isinstance(user_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", user_id) or user_id.startswith("jfe_session_"):
        raise ValueError("Invalid session account ID")
    return {"user_id": user_id}


def _session_params(user_id: str | None, limit: int, offset: int) -> JsonObject:
    if type(limit) is not int or not 1 <= limit <= 200 or type(offset) is not int or not 0 <= offset <= 1_000_000:
        raise ValueError("Invalid session page bounds")
    return {**_session_scope(user_id), "limit": limit, "offset": offset}


def _session_path(session_id: str) -> str:
    if not isinstance(session_id, str) or not _SESSION_ID.fullmatch(session_id):
        raise ValueError("Expected a session inventory ID")
    return _control_path("auth", "sessions", session_id)


def _profile_payload(username: str, password: str, display_name: str | None = None) -> JsonObject:
    if not 1 <= len(username) <= 64 or any(character in username for character in "\r\n\0"):
        raise ValueError("username is outside the supported policy")
    if not 1 <= len(password) <= 256 or "\0" in password:
        raise ValueError("password is outside the supported policy")
    payload: JsonObject = {"username": username, "password": password}
    if display_name is not None:
        if not 1 <= len(display_name.strip()) <= 80 or "\0" in display_name:
            raise ValueError("display_name is outside the supported policy")
        payload["display_name"] = display_name.strip()
    return payload


def _control_path(*segments: str) -> str:
    return "/".join([_PREFIX, *(_segment(segment) for segment in segments)])


def _document_path(project: str, document: str) -> str:
    return f"{_control_path('projects', project, 'documents')}/{_route(document)}"


@contextmanager
def _document_write() -> Iterator[dict[str, str]]:
    try:
        yield {"X-Forge-Conflict-Format": "revision-v1"}
    except ForgeHTTPError as exc:
        if exc.status_code != 409:
            raise
        detail = exc.detail
        current = None
        if isinstance(detail, dict) and detail.get("code") == "document_revision_conflict":
            digest = detail.get("current_sha256")
            if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest):
                current = digest
        elif detail not in ("Document changed on the server; reload before saving", "Document no longer exists; reload before saving"):
            raise
        raise ForgeDocumentConflict(409, "Document revision conflict", exc.request_id, exc.retry_after, current) from None


def _copy_response(response: ForgeResponse[Any], data: Any) -> ForgeResponse[Any]:
    return ForgeResponse(
        data=data,
        status_code=response.status_code,
        request_id=response.request_id,
        idempotent_replay=response.idempotent_replay,
        cache_status=response.cache_status,
    )


def _object_response(response: ForgeResponse[Any]) -> ForgeResponse[JsonObject]:
    if not isinstance(response.data, dict):
        raise ForgeHTTPError(response.status_code, "Editor control plane returned a non-object response", response.request_id)
    return response


_MESSAGE_ID = re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}")


def _member_payload(memberships: Sequence[Mapping[str, str]], active: bool, expected_revision: str | None) -> JsonObject:
    payload: JsonObject = {"memberships": [dict(value) for value in memberships], "active": active}
    if expected_revision is not None:
        if not isinstance(expected_revision, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_revision):
            raise ValueError("expected_revision must contain 64 lowercase hexadecimal characters")
        payload["expected_revision"] = expected_revision
    return payload


def _message_params(limit: int, cursor: str | None, before: datetime | None) -> JsonObject:
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError("Message limit must be between 1 and 200")
    if cursor is not None:
        if before is not None or not isinstance(cursor, str) or not _MESSAGE_ID.fullmatch(cursor):
            raise ValueError("Supply only a valid message cursor or before")
        return {"limit": limit, "cursor": cursor}
    if before is not None:
        if not isinstance(before, datetime):
            raise ValueError("before must be a datetime")
        return {"limit": limit, "before": before.isoformat()}
    return {"limit": limit}


def _message_page(response: ForgeResponse[Any], limit: int, cursor: str | None) -> ForgeResponse[JsonObject]:
    data = _object_response(response).data
    if cursor is None and "has_more" not in data and "next_cursor" not in data:
        return response
    rows = data.get("messages")
    if not isinstance(rows, list) or len(rows) > limit or any(not isinstance(row, dict) for row in rows):
        raise ForgeHTTPError(response.status_code, "Invalid message page", response.request_id)
    more = data.get("has_more")
    if type(more) is not bool or "next_cursor" not in data or (more and not rows):
        raise ForgeHTTPError(response.status_code, "Missing message continuation metadata", response.request_id)
    ids = [row.get("id") for row in rows]
    if any(not isinstance(key, str) or not _MESSAGE_ID.fullmatch(key) for key in ids) or cursor in ids or len(set(ids)) != len(ids):
        raise ForgeHTTPError(response.status_code, "Invalid or repeated message ID", response.request_id)
    if data["next_cursor"] != (ids[0] if more else None):
        raise ForgeHTTPError(response.status_code, "Invalid message continuation", response.request_id)
    return response


class _MessageHistory:
    def __init__(self, max_items: int, cursor: str | None):
        if type(max_items) is not int or not 1 <= max_items <= 100_000:
            raise ValueError("max_items must be between 1 and 100000")
        self.remaining = max_items
        self.cursor = cursor
        self.seen = {cursor} if cursor is not None else set()

    def consume(self, page: ForgeResponse[JsonObject]) -> Iterator[JsonObject]:
        if "has_more" not in page.data:
            raise ForgeHTTPError(page.status_code, "Server does not support cursor history", page.request_id)
        rows = page.data["messages"]
        for row in rows:
            if row["id"] in self.seen:
                raise ForgeHTTPError(page.status_code, "Repeated message in history", page.request_id)
            self.seen.add(row["id"])
        self.remaining -= len(rows)
        self.cursor = page.data["next_cursor"]
        return reversed(rows)


_DIRECTORY_FDS = os.name == "posix" and {os.open, os.rename, os.unlink, os.stat} <= os.supports_dir_fd


def _download_target(target: str | os.PathLike[str], overwrite: bool) -> tuple[Path, os.stat_result]:
    if type(overwrite) is not bool:
        raise TypeError("overwrite must be a boolean")
    requested = Path(target)
    if requested.name in {"", ".", ".."}:
        raise ValueError("attachment destination must include a file name")
    parent = requested.parent.resolve(strict=True)
    identity = parent.lstat()
    if not stat.S_ISDIR(identity.st_mode):
        raise ValueError("attachment destination parent must be an existing directory")
    destination = parent / requested.name
    try:
        current = destination.lstat()
    except FileNotFoundError:
        pass
    else:
        if stat.S_ISDIR(current.st_mode):
            raise ValueError("attachment destination cannot be a directory")
        if not overwrite:
            raise FileExistsError("attachment destination already exists")
    return destination, identity


def _check_parent(parent: Path, identity: os.stat_result) -> None:
    try:
        current = parent.lstat()
    except OSError as exc:
        raise ValueError("attachment destination parent changed") from exc
    if not stat.S_ISDIR(current.st_mode) or not os.path.samestat(identity, current):
        raise ValueError("attachment destination parent changed")


@contextmanager
def _destination_directory(parent: Path, identity: os.stat_result) -> Iterator[int | None]:
    _check_parent(parent, identity)
    if not _DIRECTORY_FDS:
        yield None
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    directory = os.open(parent, flags)
    try:
        if not os.path.samestat(identity, os.fstat(directory)):
            raise ValueError("attachment destination parent changed")
        yield directory
    finally:
        os.close(directory)


def _atomic_save(temporary: Path, final: Path, directory: int | None, overwrite: bool) -> None:
    if overwrite:
        os.replace(temporary, final, src_dir_fd=directory, dst_dir_fd=directory)
    elif os.name == "nt":
        # Windows rename refuses an occupied name.
        os.rename(temporary, final)
    else:
        # Atomic create-if-absent, even if a writer raced the initial check.
        os.link(temporary, final, src_dir_fd=directory, dst_dir_fd=directory)


@dataclass
class _DownloadOutcome:
    committed: bool = False
    durability_error: ForgeAttachmentDurabilityError | None = None


@contextmanager
def _stage_download(target: tuple[Path, os.stat_result], overwrite: bool, outcome: _DownloadOutcome) -> Iterator[BinaryIO]:
    destination, identity = target
    parent = destination.parent
    try:
        with _destination_directory(parent, identity) as directory:
            # Keep all operations relative to the same open directory where supported.
            base = Path() if directory is not None else parent
            temporary = base / f".forge-{secrets.token_hex(16)}.tmp"
            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0)
            descriptor = os.open(temporary, flags, 0o600, dir_fd=directory)
            try:
                with os.fdopen(descriptor, "wb") as handle:
                    if directory is None:
                        _check_parent(parent, identity)
                    yield handle
                    handle.flush()
                    os.fsync(handle.fileno())
                _check_parent(parent, identity)
                final = base / destination.name
                _atomic_save(temporary, final, directory, overwrite)
                outcome.committed = True
                if not overwrite and os.name != "nt":
                    os.unlink(temporary, dir_fd=directory)
                if directory is not None:
                    os.fsync(directory)
            finally:
                if not outcome.committed:
                    if directory is None:
                        _check_parent(parent, identity)
                    try:
                        os.unlink(temporary, dir_fd=directory)
                    except FileNotFoundError:
                        pass
    except OSError as exc:
        if outcome.committed:
            outcome.durability_error = ForgeAttachmentDurabilityError(destination)
            raise outcome.durability_error from exc
        raise


@asynccontextmanager
async def _stage_download_async(target: tuple[Path, os.stat_result], overwrite: bool, outcome: _DownloadOutcome) -> AsyncIterator[BinaryIO]:
    stage = _stage_download(target, overwrite, outcome)
    try:
        yield await run_io(stage.__enter__)
    except BaseException as exc:
        # Tell the staging context to discard partial output, including on cancellation.
        await run_io(stage.__exit__, type(exc), exc, exc.__traceback__)
        raise
    else:
        await run_io(stage.__exit__, None, None, None)


@contextmanager
def _open_attachment(source: str | os.PathLike[str], max_bytes: int) -> Iterator[tuple[str, BinaryIO]]:
    """Open and snapshot a regular file without following a path-swap symlink."""

    path = Path(source)
    if not path.name or len(path.name) > 255 or any(character in path.name for character in '\r\n\0";'):
        raise ValueError("attachment source has an unsafe file name")
    try:
        before = path.lstat()
    except OSError as exc:
        raise ValueError("attachment source is unavailable") from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise ValueError("attachment source must be a regular non-symlink file")

    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ValueError("attachment source could not be opened safely") from exc

    snapshot: BinaryIO | None = None
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
            raise ValueError("attachment source changed while it was being opened")
        if not 0 <= opened.st_size <= max_bytes:
            raise ValueError("attachment source exceeds max_attachment_bytes")
        snapshot = tempfile.SpooledTemporaryFile(max_size=min(max_bytes, 1024 * 1024), mode="w+b")
        with os.fdopen(descriptor, "rb", closefd=True) as handle:
            descriptor = -1
            remaining = max_bytes + 1
            while remaining:
                chunk = handle.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                snapshot.write(chunk)
                remaining -= len(chunk)
            after = os.fstat(handle.fileno())
        if snapshot.tell() > max_bytes:
            raise ValueError("attachment source exceeds max_attachment_bytes")
        identity_before = (
            opened.st_dev,
            opened.st_ino,
            opened.st_size,
            opened.st_mtime_ns,
            opened.st_ctime_ns,
        )
        identity_after = (
            after.st_dev,
            after.st_ino,
            after.st_size,
            after.st_mtime_ns,
            after.st_ctime_ns,
        )
        if identity_before != identity_after or snapshot.tell() != opened.st_size:
            raise ValueError("attachment source changed while it was being read")
        snapshot.seek(0)
        yield path.name, snapshot
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if snapshot is not None:
            snapshot.close()


@asynccontextmanager
async def _open_attachment_async(source: str | os.PathLike[str], max_bytes: int) -> AsyncIterator[tuple[str, BinaryIO]]:
    attachment = _open_attachment(source, max_bytes)
    try:
        yield await run_io(attachment.__enter__)
    finally:
        # run_io drains an interrupted snapshot/read before its file closes.
        await run_io(attachment.__exit__, None, None, None)


class _ControlPlaneBase:
    def _initialize_control_plane(self, base_url: str, *, allow_insecure_http: bool, max_attachment_bytes: int) -> None:
        self._base_url = _base_url(base_url, allow_insecure_http=allow_insecure_http)
        self.max_attachment_bytes = _validate_response_budget(max_attachment_bytes, 512 * 1024**2, name="max_attachment_bytes")
        self._session_lock = RLock()
        self._session = bytearray()
        self._session_revision = 0
        self._current_session_id: str | None = None
        self._authentication_revision = 0

    @property
    def has_session(self) -> bool:
        with self._session_lock:
            return bool(self._session)

    def set_session_token(self, token: str) -> None:
        with self._session_lock:
            encoded = _credential(token, name="session token", pattern=_SESSION_TOKEN).encode("ascii")
            self.clear_session()
            self._session.extend(encoded)

    def clear_session(self) -> None:
        with self._session_lock:
            self._current_session_id = None
            self._session_revision += 1
            self._authentication_revision += 1
            for index in range(len(self._session)):
                self._session[index] = 0
            self._session.clear()

    def _session_page(self, response: ForgeResponse[Any], revision: int, limit: int) -> ForgeResponse[JsonObject]:
        data = _object_response(response).data
        rows = data.get("sessions")
        if not isinstance(rows, list) or len(rows) > limit or type(data.get("has_more")) is not bool:
            raise ForgeHTTPError(response.status_code, "Invalid session inventory", response.request_id)
        current = None
        for row in rows:
            if (
                not isinstance(row, dict)
                or type(row.get("current")) is not bool
                or not isinstance(row.get("id"), str)
                or not _SESSION_ID.fullmatch(row["id"])
                or (row["current"] and current is not None)
            ):
                raise ForgeHTTPError(response.status_code, "Invalid session record", response.request_id)
            if row["current"]:
                current = row["id"]
        with self._session_lock:
            if current is not None and revision == self._session_revision:
                self._current_session_id = current
        return response

    def _session_revoked(self, session_id: str, revision: int) -> None:
        with self._session_lock:
            if revision == self._session_revision and session_id == self._current_session_id:
                self.clear_session()

    def _headers(self, *, authenticated: bool, extra: Mapping[str, str] | None = None) -> dict[str, str]:
        with self._session_lock:
            values = {
                "Cache-Control": "no-store",
                "Pragma": "no-cache",
                "User-Agent": _USER_AGENT,
            }
            if authenticated:
                if not self.has_session:
                    raise ForgeSessionError("Sign in to the Editor control plane first")
                values["Authorization"] = f"Bearer {self._session.decode('ascii')}"
            for name, value in (extra or {}).items():
                if any(character in name or character in value for character in "\r\n\0"):
                    raise ValueError("control-plane headers cannot contain control characters")
                values[name] = value
            return values

    @contextmanager
    def _download_headers(self) -> Iterator[dict[str, str]]:
        with self._session_lock:
            revision = self._session_revision
            headers = self._headers(authenticated=True)
        try:
            yield headers
        except ForgeHTTPError as exc:
            if exc.status_code == 401:
                with self._session_lock:
                    if revision == self._session_revision:
                        self.clear_session()
                raise ForgeSessionExpired(exc.status_code, exc.detail, exc.request_id, exc.retry_after) from exc
            raise

    def _begin_authentication(self) -> int:
        with self._session_lock:
            # A later attempt supersedes pending logins, but the active bearer still
            # belongs to its original revision until we commit a replacement.
            self._authentication_revision += 1
            return self._authentication_revision

    def _adopt_authentication(self, response: ForgeResponse[Any], *, revision: int) -> ForgeResponse[JsonObject]:
        with self._session_lock:
            if revision != self._authentication_revision:
                raise ForgeSessionError("Session changed while authentication was pending; discard the stale response")
            payload = dict(response.data) if isinstance(response.data, dict) else {}
            token = payload.pop("access_token", None)
            ttl = payload.get("expires_in")
            profile = payload.get("profile")
            if (
                not isinstance(token, str)
                or not _SESSION_TOKEN.fullmatch(token)
                or payload.get("token_type") != "Bearer"
                or type(ttl) is not int
                or ttl <= 0
                or not isinstance(profile, dict)
                or not profile
            ):
                raise ForgeSessionError("Editor authentication response did not contain a valid session")
            self.set_session_token(token)
            return _copy_response(response, payload)

    def call_client_url(self, call_client_path: str, ticket: str) -> str:
        _credential(ticket, name="call ticket", pattern=_CALL_TICKET)
        parsed = urlsplit(call_client_path)
        if (
            parsed.scheme
            or parsed.netloc
            or parsed.query
            or parsed.fragment
            or "\\" in call_client_path
            or any(character in call_client_path for character in "\r\n\0")
            or unquote(parsed.path) != parsed.path
            or _CALL_CLIENT_PATH.fullmatch(parsed.path) is None
        ):
            raise ValueError("call_client_path must be the safe same-origin Forge call path")
        target = urlsplit(urljoin(self._base_url, parsed.path.lstrip("/")))
        return urlunsplit((target.scheme, target.netloc, target.path, "", urlencode({"ticket": ticket})))


class EditorControlPlaneClient(_ControlPlaneBase):
    """Synchronous account and team client for the v0.5.2 Editor control plane.

    Sessions are kept in a zeroable in-memory buffer, never persisted by this client, and
    removed from returned authentication payloads to reduce accidental logging.
    """

    def __init__(
        self,
        base_url: str,
        *,
        timeout: float = 15.0,
        max_response_bytes: int = 8 * 1024 * 1024,
        max_attachment_bytes: int = _DEFAULT_ATTACHMENT_LIMIT,
        allow_insecure_http: bool = False,
        transport: httpx.BaseTransport | None = None,
        transport_options: TransportOptions | None = None,
    ):
        self._initialize_control_plane(
            base_url,
            allow_insecure_http=allow_insecure_http,
            max_attachment_bytes=max_attachment_bytes,
        )
        self._transport = ForgeClient(
            self._base_url,
            timeout=timeout,
            max_response_bytes=_validate_response_budget(max_response_bytes, _DEFAULT_RESPONSE_CEILING),
            max_response_bytes_ceiling=max(_DEFAULT_RESPONSE_CEILING, self.max_attachment_bytes),
            allow_insecure_http=allow_insecure_http,
            transport=transport,
            transport_options=transport_options,
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = _OMITTED,
        files: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        authenticated: bool = True,
        revoke_self: bool = False,
        logout: bool = False,
        extra_headers: Mapping[str, str] | None = None,
        expect_json: bool = True,
        max_response_bytes: int | None = None,
    ) -> ForgeResponse[Any]:
        clear = logout
        revision = None
        try:
            with self._session_lock:
                revision = self._session_revision
                headers = self._headers(authenticated=authenticated, extra=extra_headers)
            response = self._transport.request(
                method,
                path,
                json_body=json_body,
                files=files,
                params=params,
                headers=headers,
                expect_json=expect_json,
                max_response_bytes=max_response_bytes,
            )
            if revoke_self and response.status_code == 204:
                clear = True
            return response
        except ForgeHTTPError as exc:
            if authenticated and exc.status_code == 401:
                clear = True
                raise ForgeSessionExpired(exc.status_code, exc.detail, exc.request_id, exc.retry_after) from exc
            raise
        finally:
            if clear:
                with self._session_lock:
                    if revision == self._session_revision:
                        self.clear_session()

    def setup_status(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("setup", "status"), authenticated=False))

    def setup_founder(self, setup_token: str, username: str, password: str, display_name: str) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        token = _credential(setup_token, name="setup token", minimum=32)
        response = self._request(
            "POST",
            _control_path("setup", "founder"),
            json_body=_profile_payload(username, password, display_name),
            authenticated=False,
            extra_headers={"X-Forge-Setup-Token": token},
        )
        return self._adopt_authentication(response, revision=revision)

    def login(self, username: str, password: str) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        return self._adopt_authentication(
            self._request(
                "POST",
                _control_path("auth", "login"),
                json_body=_profile_payload(username, password),
                authenticated=False,
            ),
            revision=revision,
        )

    def register(self, invitation: str, username: str, password: str, display_name: str) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        payload = _profile_payload(username, password, display_name)
        payload["invitation"] = _credential(invitation, name="invitation", pattern=_INVITATION_TOKEN)
        return self._adopt_authentication(
            self._request("POST", _control_path("auth", "register"), json_body=payload, authenticated=False), revision=revision
        )

    def sessions(self, *, user_id: str | None = None, limit: int = 50, offset: int = 0) -> ForgeResponse[JsonObject]:
        params = _session_params(user_id, limit, offset)
        with self._session_lock:
            revision = self._session_revision
        response = self._request("GET", _control_path("auth", "sessions"), params=params)
        return self._session_page(response, revision, limit)

    def revoke_session(self, session_id: str, *, user_id: str | None = None) -> ForgeResponse[Any]:
        with self._session_lock:
            revision = self._session_revision
        response = self._request("DELETE", _session_path(session_id), params=_session_scope(user_id), expect_json=False)
        if response.status_code == 204:
            self._session_revoked(session_id, revision)
        return response

    def revoke_all_sessions(self, *, user_id: str | None = None) -> ForgeResponse[Any]:
        return self._request(
            "POST",
            _control_path("auth", "sessions", "revoke-all"),
            params=_session_scope(user_id),
            expect_json=False,
            revoke_self=user_id is None,
        )

    def logout(self) -> ForgeResponse[Any]:
        return self._request("POST", _control_path("auth", "logout"), expect_json=False, logout=True)

    def capabilities(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("capabilities")))

    def profile(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("me")))

    def update_profile(self, values: Mapping[str, str]) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("PATCH", _control_path("me"), json_body=dict(values)))

    def projects(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("projects")))

    def create_project(self, name: str, slug: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("projects"), json_body={"name": name, "slug": slug}))

    def documents(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("projects", project, "documents")))

    def document(self, project: str, document: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _document_path(project, document)))

    def save_document(self, project: str, document: str, content: str, expected_sha256: str) -> ForgeResponse[JsonObject]:
        with _document_write() as headers:
            return _object_response(
                self._request(
                    "PUT",
                    _document_path(project, document),
                    extra_headers=headers,
                    json_body={"content": content, "expected_sha256": expected_sha256},
                )
            )

    def validate_project(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("projects", project, "validate")))

    def roles(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("roles")))

    def create_role(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("roles"), json_body=dict(values)))

    def update_role(self, role_id: str, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("PUT", _control_path("roles", role_id), json_body=dict(values)))

    def members(self) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("members")))

    def update_member(
        self,
        user_id: str,
        memberships: Sequence[Mapping[str, str]],
        *,
        active: bool = True,
        expected_revision: str | None = None,
    ) -> ForgeResponse[Any]:
        return self._request(
            "PUT",
            _control_path("members", user_id),
            json_body=_member_payload(memberships, active, expected_revision),
            expect_json=False,
        )

    def create_invitation(
        self,
        memberships: Sequence[Mapping[str, str]],
        *,
        expires_hours: int = 24,
    ) -> ForgeResponse[JsonObject]:
        return _object_response(
            self._request(
                "POST",
                _control_path("invitations"),
                json_body={"memberships": [dict(value) for value in memberships], "expires_hours": expires_hours},
            )
        )

    def areas(self, project: str = "*") -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("areas"), params={"project": project}))

    def create_area(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("areas"), json_body=dict(values)))

    def messages(
        self, area_id: str, *, limit: int = 100, cursor: str | None = None, before: datetime | None = None
    ) -> ForgeResponse[JsonObject]:
        params = _message_params(limit, cursor, before)
        response = self._request("GET", _control_path("areas", area_id, "messages"), params=params)
        return _message_page(response, limit, cursor)

    def iter_messages(
        self, area_id: str, *, page_size: int = 100, max_items: int = 10_000, cursor: str | None = None, before: datetime | None = None
    ) -> Iterator[JsonObject]:
        """Yield newest messages first across cursor pages, up to max_items."""
        _message_params(page_size, cursor, before)
        history = _MessageHistory(max_items, cursor)
        while history.remaining:
            page = self.messages(area_id, limit=min(page_size, history.remaining), cursor=history.cursor, before=before)
            yield from history.consume(page)
            if history.cursor is None:
                return
            before = None
            del page

    def post_message(self, area_id: str, body: str, *, announcement: bool = False) -> ForgeResponse[JsonObject]:
        return _object_response(
            self._request(
                "POST",
                _control_path("areas", area_id, "messages"),
                json_body={"body": body, "kind": "announcement" if announcement else "message"},
            )
        )

    def notes(self, project: str = "*") -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("notes"), params={"project": project}))

    def create_note(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("notes"), json_body=dict(values)))

    def database_catalog(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("projects", project, "databases")))

    def database_rows(
        self,
        project: str,
        alias: str,
        table: str,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> ForgeResponse[JsonObject]:
        return _object_response(
            self._request(
                "GET",
                _control_path("projects", project, "databases", alias, "tables", table, "rows"),
                params={"limit": limit, "offset": offset},
            )
        )

    def attachments(self, area_id: str, *, limit: int = 100) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("GET", _control_path("areas", area_id, "attachments"), params={"limit": limit}))

    def upload_attachment(self, area_id: str, source: str | os.PathLike[str]) -> ForgeResponse[JsonObject]:
        with _open_attachment(source, self.max_attachment_bytes) as (name, handle):
            response = self._request(
                "POST",
                _control_path("areas", area_id, "attachments"),
                files={"upload": (name, handle, "application/octet-stream")},
            )
        return _object_response(response)

    @contextmanager
    def stream_attachment(
        self, attachment_id: str, *, expected_sha256: str | None = None, expected_size: int | None = None
    ) -> Iterator[ForgeResponse[Iterator[bytes]]]:
        with ExitStack() as stack:
            with self._download_headers() as headers:
                response = stack.enter_context(
                    self._transport.stream_bytes(
                        _control_path("attachments", attachment_id),
                        headers=headers,
                        max_response_bytes=self.max_attachment_bytes,
                        expected_sha256=expected_sha256,
                        expected_size=expected_size,
                    )
                )
                if response.status_code != 200:
                    raise ForgeHTTPError(response.status_code, "Expected a complete attachment", response.request_id)
            yield response

    def download_attachment(
        self,
        attachment_id: str,
        target: str | os.PathLike[str],
        *,
        overwrite: bool = True,
        expected_sha256: str | None = None,
        expected_size: int | None = None,
    ) -> ForgeResponse[Path]:
        destination = _download_target(target, overwrite)
        with self.stream_attachment(attachment_id, expected_sha256=expected_sha256, expected_size=expected_size) as response:
            with _stage_download(destination, overwrite, _DownloadOutcome()) as handle:
                for chunk in response.data:
                    if not isinstance(chunk, bytes):
                        raise ForgeHTTPError(response.status_code, "Attachment response was not binary", response.request_id)
                    handle.write(chunk)
        return _copy_response(response, destination[0])

    def start_call(self, area_id: str, *, mode: str = "video") -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("calls"), json_body={"area_id": area_id, "mode": mode}))

    def call_ticket(self, call_id: str) -> ForgeResponse[JsonObject]:
        return _object_response(self._request("POST", _control_path("calls", call_id, "ticket")))

    def audit(self, *, project: str | None = None, limit: int = 100) -> ForgeResponse[JsonObject]:
        params: dict[str, Any] = {"limit": limit}
        if project is not None:
            params["project"] = project
        return _object_response(self._request("GET", _control_path("audit"), params=params))

    def close(self) -> None:
        self.clear_session()
        self._transport.close()

    def __enter__(self) -> EditorControlPlaneClient:
        return self

    def __exit__(self, *_args: Any) -> None:
        self.close()


class AsyncEditorControlPlaneClient(_ControlPlaneBase):
    """Asynchronous account and team client for the v0.5.2 Editor control plane."""

    def __init__(
        self,
        base_url: str,
        *,
        timeout: float = 15.0,
        max_response_bytes: int = 8 * 1024 * 1024,
        max_attachment_bytes: int = _DEFAULT_ATTACHMENT_LIMIT,
        allow_insecure_http: bool = False,
        transport: httpx.AsyncBaseTransport | None = None,
        transport_options: TransportOptions | None = None,
    ):
        self._initialize_control_plane(
            base_url,
            allow_insecure_http=allow_insecure_http,
            max_attachment_bytes=max_attachment_bytes,
        )
        self._transport = AsyncForgeClient(
            self._base_url,
            timeout=timeout,
            max_response_bytes=_validate_response_budget(max_response_bytes, _DEFAULT_RESPONSE_CEILING),
            max_response_bytes_ceiling=max(_DEFAULT_RESPONSE_CEILING, self.max_attachment_bytes),
            allow_insecure_http=allow_insecure_http,
            transport=transport,
            transport_options=transport_options,
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = _OMITTED,
        files: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        authenticated: bool = True,
        revoke_self: bool = False,
        extra_headers: Mapping[str, str] | None = None,
        expect_json: bool = True,
        max_response_bytes: int | None = None,
    ) -> ForgeResponse[Any]:
        with self._session_lock:
            revision = self._session_revision
            headers = self._headers(authenticated=authenticated, extra=extra_headers)
        try:
            response = await self._transport.request(
                method,
                path,
                json_body=json_body,
                files=files,
                params=params,
                headers=headers,
                expect_json=expect_json,
                max_response_bytes=max_response_bytes,
            )
            if revoke_self and response.status_code == 204:
                with self._session_lock:
                    if revision == self._session_revision:
                        self.clear_session()
            return response
        except ForgeHTTPError as exc:
            if authenticated and exc.status_code == 401:
                with self._session_lock:
                    if revision == self._session_revision:
                        self.clear_session()
                raise ForgeSessionExpired(exc.status_code, exc.detail, exc.request_id, exc.retry_after) from exc
            raise

    async def setup_status(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("setup", "status"), authenticated=False))

    async def setup_founder(
        self,
        setup_token: str,
        username: str,
        password: str,
        display_name: str,
    ) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        token = _credential(setup_token, name="setup token", minimum=32)
        response = await self._request(
            "POST",
            _control_path("setup", "founder"),
            json_body=_profile_payload(username, password, display_name),
            authenticated=False,
            extra_headers={"X-Forge-Setup-Token": token},
        )
        return self._adopt_authentication(response, revision=revision)

    async def login(self, username: str, password: str) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        response = await self._request(
            "POST",
            _control_path("auth", "login"),
            json_body=_profile_payload(username, password),
            authenticated=False,
        )
        return self._adopt_authentication(response, revision=revision)

    async def register(
        self,
        invitation: str,
        username: str,
        password: str,
        display_name: str,
    ) -> ForgeResponse[JsonObject]:
        revision = self._begin_authentication()
        payload = _profile_payload(username, password, display_name)
        payload["invitation"] = _credential(invitation, name="invitation", pattern=_INVITATION_TOKEN)
        response = await self._request("POST", _control_path("auth", "register"), json_body=payload, authenticated=False)
        return self._adopt_authentication(response, revision=revision)

    async def sessions(self, *, user_id: str | None = None, limit: int = 50, offset: int = 0) -> ForgeResponse[JsonObject]:
        params = _session_params(user_id, limit, offset)
        with self._session_lock:
            revision = self._session_revision
        response = await self._request("GET", _control_path("auth", "sessions"), params=params)
        return self._session_page(response, revision, limit)

    async def revoke_session(self, session_id: str, *, user_id: str | None = None) -> ForgeResponse[Any]:
        with self._session_lock:
            revision = self._session_revision
        response = await self._request("DELETE", _session_path(session_id), params=_session_scope(user_id), expect_json=False)
        if response.status_code == 204:
            self._session_revoked(session_id, revision)
        return response

    async def revoke_all_sessions(self, *, user_id: str | None = None) -> ForgeResponse[Any]:
        return await self._request(
            "POST",
            _control_path("auth", "sessions", "revoke-all"),
            params=_session_scope(user_id),
            expect_json=False,
            revoke_self=user_id is None,
        )

    async def logout(self) -> ForgeResponse[Any]:
        revision = self._session_revision
        try:
            return await self._request("POST", _control_path("auth", "logout"), expect_json=False)
        finally:
            if revision == self._session_revision:
                self.clear_session()

    async def capabilities(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("capabilities")))

    async def profile(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("me")))

    async def update_profile(self, values: Mapping[str, str]) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("PATCH", _control_path("me"), json_body=dict(values)))

    async def projects(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("projects")))

    async def create_project(self, name: str, slug: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("projects"), json_body={"name": name, "slug": slug}))

    async def documents(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("projects", project, "documents")))

    async def document(self, project: str, document: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _document_path(project, document)))

    async def save_document(
        self,
        project: str,
        document: str,
        content: str,
        expected_sha256: str,
    ) -> ForgeResponse[JsonObject]:
        with _document_write() as headers:
            return _object_response(
                await self._request(
                    "PUT",
                    _document_path(project, document),
                    extra_headers=headers,
                    json_body={"content": content, "expected_sha256": expected_sha256},
                )
            )

    async def validate_project(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("projects", project, "validate")))

    async def roles(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("roles")))

    async def create_role(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("roles"), json_body=dict(values)))

    async def update_role(self, role_id: str, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("PUT", _control_path("roles", role_id), json_body=dict(values)))

    async def members(self) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("members")))

    async def update_member(
        self,
        user_id: str,
        memberships: Sequence[Mapping[str, str]],
        *,
        active: bool = True,
        expected_revision: str | None = None,
    ) -> ForgeResponse[Any]:
        return await self._request(
            "PUT",
            _control_path("members", user_id),
            json_body=_member_payload(memberships, active, expected_revision),
            expect_json=False,
        )

    async def create_invitation(
        self,
        memberships: Sequence[Mapping[str, str]],
        *,
        expires_hours: int = 24,
    ) -> ForgeResponse[JsonObject]:
        return _object_response(
            await self._request(
                "POST",
                _control_path("invitations"),
                json_body={"memberships": [dict(value) for value in memberships], "expires_hours": expires_hours},
            )
        )

    async def areas(self, project: str = "*") -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("areas"), params={"project": project}))

    async def create_area(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("areas"), json_body=dict(values)))

    async def messages(
        self, area_id: str, *, limit: int = 100, cursor: str | None = None, before: datetime | None = None
    ) -> ForgeResponse[JsonObject]:
        params = _message_params(limit, cursor, before)
        response = await self._request("GET", _control_path("areas", area_id, "messages"), params=params)
        return _message_page(response, limit, cursor)

    async def iter_messages(
        self, area_id: str, *, page_size: int = 100, max_items: int = 10_000, cursor: str | None = None, before: datetime | None = None
    ) -> AsyncIterator[JsonObject]:
        """Yield newest messages first across cursor pages, up to max_items."""
        _message_params(page_size, cursor, before)
        history = _MessageHistory(max_items, cursor)
        while history.remaining:
            page = await self.messages(area_id, limit=min(page_size, history.remaining), cursor=history.cursor, before=before)
            for row in history.consume(page):
                yield row
            if history.cursor is None:
                return
            before = None
            del page

    async def post_message(
        self,
        area_id: str,
        body: str,
        *,
        announcement: bool = False,
    ) -> ForgeResponse[JsonObject]:
        return _object_response(
            await self._request(
                "POST",
                _control_path("areas", area_id, "messages"),
                json_body={"body": body, "kind": "announcement" if announcement else "message"},
            )
        )

    async def notes(self, project: str = "*") -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("notes"), params={"project": project}))

    async def create_note(self, values: Mapping[str, Any]) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("notes"), json_body=dict(values)))

    async def database_catalog(self, project: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("projects", project, "databases")))

    async def database_rows(
        self,
        project: str,
        alias: str,
        table: str,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> ForgeResponse[JsonObject]:
        return _object_response(
            await self._request(
                "GET",
                _control_path("projects", project, "databases", alias, "tables", table, "rows"),
                params={"limit": limit, "offset": offset},
            )
        )

    async def attachments(self, area_id: str, *, limit: int = 100) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("GET", _control_path("areas", area_id, "attachments"), params={"limit": limit}))

    async def upload_attachment(self, area_id: str, source: str | os.PathLike[str]) -> ForgeResponse[JsonObject]:
        async with _open_attachment_async(source, self.max_attachment_bytes) as (name, handle):
            response = await self._request(
                "POST",
                _control_path("areas", area_id, "attachments"),
                files={"upload": (name, handle, "application/octet-stream")},
            )
        return _object_response(response)

    @asynccontextmanager
    async def stream_attachment(
        self, attachment_id: str, *, expected_sha256: str | None = None, expected_size: int | None = None
    ) -> AsyncIterator[ForgeResponse[AsyncIterator[bytes]]]:
        async with AsyncExitStack() as stack:
            with self._download_headers() as headers:
                response = await stack.enter_async_context(
                    self._transport.stream_bytes(
                        _control_path("attachments", attachment_id),
                        headers=headers,
                        max_response_bytes=self.max_attachment_bytes,
                        expected_sha256=expected_sha256,
                        expected_size=expected_size,
                    )
                )
                if response.status_code != 200:
                    raise ForgeHTTPError(response.status_code, "Expected a complete attachment", response.request_id)
            yield response

    async def download_attachment(
        self,
        attachment_id: str,
        target: str | os.PathLike[str],
        *,
        overwrite: bool = True,
        expected_sha256: str | None = None,
        expected_size: int | None = None,
    ) -> ForgeResponse[Path]:
        destination = await run_io(_download_target, target, overwrite)
        outcome = _DownloadOutcome()
        try:
            async with self.stream_attachment(attachment_id, expected_sha256=expected_sha256, expected_size=expected_size) as response:
                async with _stage_download_async(destination, overwrite, outcome) as handle:
                    async for chunk in response.data:
                        if not isinstance(chunk, bytes):
                            raise ForgeHTTPError(response.status_code, "Attachment response was not binary", response.request_id)
                        await run_io(handle.write, chunk)
        except asyncio.CancelledError:
            # run_io drains the final worker before this state is inspected.
            if outcome.committed:
                raise ForgeAttachmentCommittedOnCancel(destination[0]) from outcome.durability_error
            raise
        return _copy_response(response, destination[0])

    async def start_call(self, area_id: str, *, mode: str = "video") -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("calls"), json_body={"area_id": area_id, "mode": mode}))

    async def call_ticket(self, call_id: str) -> ForgeResponse[JsonObject]:
        return _object_response(await self._request("POST", _control_path("calls", call_id, "ticket")))

    async def audit(self, *, project: str | None = None, limit: int = 100) -> ForgeResponse[JsonObject]:
        params: dict[str, Any] = {"limit": limit}
        if project is not None:
            params["project"] = project
        return _object_response(await self._request("GET", _control_path("audit"), params=params))

    async def aclose(self) -> None:
        self.clear_session()
        await self._transport.aclose()

    async def __aenter__(self) -> AsyncEditorControlPlaneClient:
        return self

    async def __aexit__(self, *_args: Any) -> None:
        await self.aclose()
