from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from hashlib import sha256
from sys import float_info
from time import monotonic
from typing import Any, Literal

import httpx

from .errors import ForgeHTTPError, ForgePaginationLimit
from .models import ForgeResponse, JsonObject


class Pagination:
    """Shared bounded traversal state for sync and async clients."""

    def __init__(
        self,
        params: Mapping[str, Any] | None,
        page_size: int,
        max_items: int,
        mode: Literal["offset", "cursor"],
        *,
        max_pages: int | None = None,
        traversal_timeout: float | None = None,
    ):
        if max_pages is not None and (type(max_pages) is not int or not 1 <= max_pages <= 1_000_000):
            raise ValueError("max_pages must be between 1 and 1000000")
        if traversal_timeout is not None and (type(traversal_timeout) not in (float, int) or not 0 < traversal_timeout <= float_info.max):
            raise ValueError("traversal_timeout must be finite and positive")
        self.deadline = None if traversal_timeout is None else monotonic() + traversal_timeout
        self.remaining_pages = max_pages
        if type(page_size) is not int or not 1 <= page_size <= 1000:
            raise ValueError("page_size must be between 1 and 1000")
        if type(max_items) is not int or not 1 <= max_items <= 1_000_000:
            raise ValueError("max_items must be between 1 and 1000000")
        if mode not in {"offset", "cursor"}:
            raise ValueError("pagination must be offset or cursor")
        self.params = dict(params or {})
        for key, value in self.params.items():
            if isinstance(params, httpx.QueryParams):
                value = params.get_list(key)
                if len(value) == 1:
                    continue
            if isinstance(value, list):
                self.params[key] = tuple(value)
        if mode == "cursor" and {"offset", "sort"} & self.params.keys():
            raise ValueError("cursor pagination does not accept offset or sort")
        if mode == "offset" and "cursor" in self.params:
            raise ValueError("offset pagination does not accept cursor")
        offset = self.params.get("offset", 0)
        if type(offset) is not int or offset < 0:
            raise ValueError("offset must be a non-negative integer")
        cursor = self.params.get("cursor")
        if "cursor" in self.params and not self.valid_cursor(cursor):
            raise ValueError("cursor must be a non-empty bounded string")
        self.page_size = page_size
        self.max_items = max_items
        self.mode = mode
        self.offset = offset
        self.cursor = cursor
        self.seen = {cursor} if cursor is not None else set()
        self.yielded = 0

    @staticmethod
    def valid_cursor(value: Any) -> bool:
        return isinstance(value, str) and 0 < len(value) <= 8192 and all(ord(char) >= 32 and ord(char) != 127 for char in value)

    def bind(self, base_url: str, project: str, resource: str, checkpoint: str | None) -> None:
        filters = {k: v for k, v in self.params.items() if k not in {"offset", "cursor", "limit"}}
        query = httpx.QueryParams(filters)
        identity = [base_url, project, resource, self.mode, [(k, query.get_list(k)) for k in sorted(query)]]
        self._identity = sha256(json.dumps(identity).encode()).digest()
        if checkpoint is None:
            return
        if "offset" in self.params or "cursor" in self.params:
            raise ValueError("checkpoint cannot be combined with offset or cursor")
        if not isinstance(checkpoint, str) or len(checkpoint) > 8300:
            raise ValueError("Invalid checkpoint")
        position = checkpoint.split(".", 3)[-1]
        if checkpoint != self._token(position):
            raise ValueError("Invalid checkpoint or mismatched query")
        if self.mode == "offset":
            if not position.isascii() or not position.isdecimal():
                raise ValueError("Invalid offset checkpoint")
            self.offset = int(position)
        else:
            if not self.valid_cursor(position):
                raise ValueError("Invalid cursor checkpoint")
            self.cursor = position
            self.seen.add(position)

    def _token(self, position: str) -> str:
        digest = sha256(self._identity + json.dumps(position).encode()).hexdigest()
        return f"v1.{self.mode}.{digest}.{position}"

    def checkpoint(self) -> str | None:
        if not self.has_more:
            return None
        return self._token(str(self.offset if self.mode == "offset" else self.cursor))

    def _limit(self, reason: str) -> ForgePaginationLimit:
        if self.mode == "offset":
            return ForgePaginationLimit(reason, {"offset": self.offset})
        return ForgePaginationLimit(reason, {"cursor": self.cursor} if self.cursor is not None else {})

    def _check_deadline(self) -> None:
        if self.deadline is not None and monotonic() >= self.deadline:
            raise self._limit("traversal_timeout")

    def next_query(self) -> dict[str, Any]:
        self._check_deadline()
        if self.remaining_pages is not None:
            if self.remaining_pages == 0:
                raise self._limit("max_pages")
            self.remaining_pages -= 1
        return self.query()

    def query(self) -> dict[str, Any]:
        query = {**self.params, "limit": min(self.page_size, self.max_items - self.yielded)}
        if self.mode == "offset":
            query["offset"] = self.offset
        elif self.cursor is not None:
            query["cursor"] = self.cursor
        return query

    def consume(self, response: ForgeResponse[Any]) -> tuple[list[JsonObject], bool]:
        def invalid(detail: str) -> None:
            raise ForgeHTTPError(response.status_code, detail, response.request_id)

        self._check_deadline()
        data = response.data
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            invalid("List response does not contain an items array")
        items = data["items"]
        limit = self.query()["limit"]
        effective_limit = data.get("limit", limit)
        if type(effective_limit) is not int or not 1 <= effective_limit <= limit:
            invalid("List response contains an invalid effective limit")
        if len(items) > effective_limit or any(not isinstance(item, dict) for item in items):
            invalid("List response contains too many items or a non-object item")
        done = self.yielded + len(items) >= self.max_items
        if self.mode == "cursor":
            more = data.get("has_more")
            cursor = data.get("next_cursor")
            if type(more) is not bool:
                invalid("Cursor response must contain a boolean has_more")
            if more:
                if not items or not self.valid_cursor(cursor) or cursor in self.seen:
                    invalid("Cursor response did not advance to a new page")
                self.seen.add(cursor)
                self.cursor = cursor
            elif cursor is not None:
                invalid("Final cursor response must have a null next_cursor")
        else:
            offset = data.get("offset", self.offset)
            if type(offset) is not int or offset != self.offset:
                invalid("Offset response does not match the requested offset")
            end = self.offset + len(items)
            more = data.get("has_more", len(items) == effective_limit)
            if type(more) is not bool:
                invalid("Offset response contains an invalid has_more")
            if "total" in data:
                total = data["total"]
                if type(total) is not int or total < 0 or (items and end > total):
                    invalid("Offset response contains an invalid total")
                if "has_more" in data and more != (end < total):
                    invalid("Offset response has_more disagrees with total")
                more = end < total
            if more and not items:
                invalid("Offset response did not advance")
            self.offset = end
        self.yielded += len(items)
        self.has_more = more
        return items, done or not more


def batch_payload(payloads: Sequence[Mapping[str, Any]]) -> list[JsonObject]:
    if isinstance(payloads, (str, bytes)) or not isinstance(payloads, Sequence) or not 1 <= len(payloads) <= 5000:
        raise ValueError("batch must contain 1 to 5000 objects")
    if any(not isinstance(payload, Mapping) for payload in payloads):
        raise ValueError("batch entries must be objects")
    return [dict(payload) for payload in payloads]
