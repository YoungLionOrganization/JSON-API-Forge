from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..client import AsyncForgeClient, ForgeClient, _route, _segment
from .ddm import AsyncDDMForgeClient, DDMForgeClient, DDMResponse


def _collection(project: str, resource: str) -> str:
    return f"api/{_segment(project)}/v1/{_route(resource)}"


def _item(project: str, resource: str, item_id: str) -> str:
    return f"{_collection(project, resource)}/{_segment(item_id)}"


class YoungLionForgeClient(DDMForgeClient):
    """DDM-native facade intended for large YoungLion-backed systems."""

    def create_item(self, project: str, resource: str, payload: Any, *, idempotency_key: str | None = None) -> DDMResponse:
        return self.request("POST", _collection(project, resource), json_body=payload, idempotency_key=idempotency_key)

    def update_item(self, project: str, resource: str, item_id: str, payload: Any, *, replace: bool = False) -> DDMResponse:
        return self.request("PUT" if replace else "PATCH", _item(project, resource, item_id), json_body=payload)

    def list_items(self, project: str, resource: str, *, params: Mapping[str, Any] | None = None) -> DDMResponse:
        return self.request("GET", _collection(project, resource), params=params)

    def get_item(self, project: str, resource: str, item_id: str) -> DDMResponse:
        return self.request("GET", _item(project, resource, item_id))

    def delete_item(self, project: str, resource: str, item_id: str) -> DDMResponse:
        return self.request("DELETE", _item(project, resource, item_id))

    @classmethod
    def connect(cls, base_url: str, **kwargs: Any) -> YoungLionForgeClient:
        return cls(ForgeClient(base_url, **kwargs))

    def __enter__(self) -> YoungLionForgeClient:
        return self


class AsyncYoungLionForgeClient(AsyncDDMForgeClient):
    """DDM CRUD operations on the asynchronous Forge transport."""

    async def create_item(self, project: str, resource: str, payload: Any, *, idempotency_key: str | None = None) -> DDMResponse:
        return await self.request("POST", _collection(project, resource), json_body=payload, idempotency_key=idempotency_key)

    async def update_item(self, project: str, resource: str, item_id: str, payload: Any, *, replace: bool = False) -> DDMResponse:
        return await self.request("PUT" if replace else "PATCH", _item(project, resource, item_id), json_body=payload)

    async def list_items(self, project: str, resource: str, *, params: Mapping[str, Any] | None = None) -> DDMResponse:
        return await self.request("GET", _collection(project, resource), params=params)

    async def get_item(self, project: str, resource: str, item_id: str) -> DDMResponse:
        return await self.request("GET", _item(project, resource, item_id))

    async def delete_item(self, project: str, resource: str, item_id: str) -> DDMResponse:
        return await self.request("DELETE", _item(project, resource, item_id))

    @classmethod
    def connect(cls, base_url: str, **kwargs: Any) -> AsyncYoungLionForgeClient:
        return cls(AsyncForgeClient(base_url, **kwargs))

    async def __aenter__(self) -> AsyncYoungLionForgeClient:
        return self
