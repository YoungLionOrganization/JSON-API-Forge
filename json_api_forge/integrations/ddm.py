from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal

from ..client import AsyncForgeClient, ForgeClient, _segment
from ..errors import ForgeIntegrationError
from ..models import ForgeResponse


def _ddm_type():
    try:
        from YoungLion import DDM
    except ImportError as exc:
        raise ForgeIntegrationError("YoungLion DDM is not installed; use 'pip install json-api-forge-client[ddm]'") from exc
    return DDM


def ddm_available() -> bool:
    try:
        _ddm_type()
    except ForgeIntegrationError:
        return False
    return True


_MAX_DEPTH = 64
_MAX_ITEMS = 100_000
_MAX_TEXT_BYTES = 8 * 1024 * 1024


def _plain(value: Any) -> Any:
    active: set[int] = set()
    remaining_items = _MAX_ITEMS
    remaining_bytes = _MAX_TEXT_BYTES

    def text(item: str) -> str:
        nonlocal remaining_bytes
        if len(item) <= remaining_bytes:
            try:
                remaining_bytes -= len(item.encode("utf-8"))
            except UnicodeEncodeError as exc:
                raise ForgeIntegrationError("DDM text must be valid UTF-8") from exc
            if remaining_bytes >= 0:
                return item
        raise ForgeIntegrationError("DDM text byte budget exceeded")

    def convert(item: Any, depth: int) -> Any:
        nonlocal remaining_items
        if depth > _MAX_DEPTH:
            raise ForgeIntegrationError("DDM conversion depth exceeded")
        remaining_items -= 1
        if remaining_items < 0:
            raise ForgeIntegrationError("DDM conversion item budget exceeded")
        if item is None or isinstance(item, (int, bool)):
            return item
        if isinstance(item, str):
            return text(item)
        if isinstance(item, float):
            if not math.isfinite(item):
                raise ForgeIntegrationError("DDM numbers must be finite")
            return item

        identity = id(item)
        if identity in active:
            raise ForgeIntegrationError("DDM conversion cycle detected")
        active.add(identity)
        try:
            to_dict = getattr(item, "to_dict", None)
            if callable(to_dict):
                return convert(to_dict(), depth + 1)
            if isinstance(item, Mapping):
                result: dict[str, Any] = {}
                for key, child in item.items():
                    if not isinstance(key, str) or key in result:
                        raise ForgeIntegrationError("DDM mappings require unique string keys")
                    text(key)
                    result[key] = convert(child, depth + 1)
                return result
            if isinstance(item, (list, tuple)):
                return [convert(child, depth + 1) for child in item]
            raise ForgeIntegrationError("Unsupported value in DDM JSON payload")
        finally:
            active.remove(identity)

    try:
        return convert(value, 0)
    except RecursionError as exc:
        raise ForgeIntegrationError("DDM adapter recursion limit exceeded") from exc


def as_ddm(value: Any):
    DDM = _ddm_type()
    if isinstance(value, DDM):
        return value
    if isinstance(value, Mapping):
        return DDM(dict(value))
    return DDM({"value": value})


_RootKind = Literal["object", "array", "string", "boolean", "number", "null"]


@dataclass(frozen=True, slots=True, kw_only=True)
class DDMResponse(ForgeResponse[Any]):
    """A DDM object with the original JSON root type kept outside its keys."""

    root_kind: _RootKind

    def to_json_value(self) -> Any:
        obj = self.data.to_dict()
        return obj if self.root_kind == "object" else obj["value"]


def _response(response: ForgeResponse[Any]) -> DDMResponse:
    kind: _RootKind
    value = response.data
    if isinstance(value, Mapping):
        kind = "object"
    elif isinstance(value, list):
        kind = "array"
    elif isinstance(value, str):
        kind = "string"
    elif isinstance(value, bool):
        kind = "boolean"
    elif value is None:
        kind = "null"
    else:
        kind = "number"
    return DDMResponse(
        data=as_ddm(value),
        root_kind=kind,
        status_code=response.status_code,
        request_id=response.request_id,
        idempotent_replay=response.idempotent_replay,
        cache_status=response.cache_status,
    )


class DDMForgeClient:
    """YoungLion DDM conversion facade over a normal sync Forge client."""

    def __init__(self, client: ForgeClient):
        self.client = client

    def request(self, method: str, path: str, **kwargs: Any) -> DDMResponse:
        if "json_body" in kwargs:
            kwargs["json_body"] = _plain(kwargs["json_body"])
        response = self.client.request(method, path, **kwargs)
        return _response(response)

    def call_operation(self, project: str, operation: str, payload: Any, *, idempotency_key: str | None = None) -> DDMResponse:
        return self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            json_body=payload,
            idempotency_key=idempotency_key,
        )

    def close(self) -> None:
        self.client.close()

    def __enter__(self) -> DDMForgeClient:
        return self

    def __exit__(self, *_args: Any) -> None:
        self.close()


class AsyncDDMForgeClient:
    def __init__(self, client: AsyncForgeClient):
        self.client = client

    async def request(self, method: str, path: str, **kwargs: Any) -> DDMResponse:
        if "json_body" in kwargs:
            kwargs["json_body"] = _plain(kwargs["json_body"])
        response = await self.client.request(method, path, **kwargs)
        return _response(response)

    async def call_operation(self, project: str, operation: str, payload: Any, *, idempotency_key: str | None = None) -> DDMResponse:
        return await self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            json_body=payload,
            idempotency_key=idempotency_key,
        )

    async def aclose(self) -> None:
        await self.client.aclose()

    async def __aenter__(self) -> AsyncDDMForgeClient:
        return self

    async def __aexit__(self, *_args: Any) -> None:
        await self.aclose()
