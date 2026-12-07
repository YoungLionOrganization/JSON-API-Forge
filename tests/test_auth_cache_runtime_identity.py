from __future__ import annotations

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import create_async_engine
from starlette.requests import Request

from framework.config import ProjectConfig
from framework.security import authenticate_request, clear_api_key_auth_cache, create_api_key, init_security


@pytest.mark.asyncio
async def test_api_key_cache_isolated_across_reloaded_security_databases(tmp_path):
    first_url = f"sqlite+aiosqlite:///{tmp_path / 'first.db'}"
    second_url = f"sqlite+aiosqlite:///{tmp_path / 'second.db'}"

    def config(url):
        return ProjectConfig.model_validate(
            {
                "slug": "same-project",
                "name": "Same project",
                "databases": {"primary": {"url": url}},
                "security": {"api_key_cache_ttl_seconds": 60},
            }
        )

    first = create_async_engine(first_url)
    second = create_async_engine(second_url)
    try:
        await init_security(first)
        await init_security(second)
        made = await create_api_key(first, project_slug="same-project", name="original", roles=[], permissions=["old.read"])
        request = Request({"type": "http", "headers": [(b"x-api-key", made["api_key"].encode())], "query_string": b""})
        assert (await authenticate_request(request, config(first_url), first)).permissions == {"old.read"}
        # Simulate a new runtime generation with the same slug and empty security DB.
        with pytest.raises(HTTPException) as exc:
            await authenticate_request(request, config(second_url), second)
        assert exc.value.status_code == 401
        # The old generation may still drain in-flight work independently.
        assert (await authenticate_request(request, config(first_url), first)).permissions == {"old.read"}
    finally:
        clear_api_key_auth_cache("same-project")
        await first.dispose()
        await second.dispose()
