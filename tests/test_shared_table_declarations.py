from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import inspect

from framework.config import ProjectConfig
from framework.db import build_registry


def project(path: Path, second_columns, *, enabled=True):
    columns = {
        "id": {"type": "integer", "primary_key": True, "nullable": False},
        "name": {"type": "string", "max_length": 64},
    }
    return ProjectConfig.model_validate(
        {
            "slug": "shared",
            "name": "Shared tables",
            "databases": {"primary": {"url": f"sqlite+aiosqlite:///{path}"}},
            "resources": [
                {"path": "items", "table": "items", "auto_create": True, "columns": columns},
                {"path": "other", "table": "items", "auto_create": True, "columns": second_columns, "enabled": enabled},
            ],
        }
    )


@pytest.mark.parametrize(
    "columns",
    [
        {"id": {"type": "string", "primary_key": True, "nullable": False}, "name": {"type": "string", "max_length": 64}},
        {"id": {"type": "integer", "primary_key": True, "nullable": False}, "name": {"type": "string", "unique": True}},
        {"id": {"type": "integer", "primary_key": True, "nullable": False}},
        {"id": {"type": "integer", "primary_key": True, "nullable": False}, "name": {"type": "string", "default": "secret"}},
    ],
)
@pytest.mark.asyncio
async def test_conflicting_declarations_fail_before_any_ddl(tmp_path, columns):
    path = tmp_path / "nested" / "database.sqlite"
    cfg = project(path, columns)
    with pytest.raises(RuntimeError, match="Conflicting auto_create declarations") as error:
        await build_registry(cfg)
    assert "primary.items" in str(error.value)
    assert "secret" not in str(error.value)
    assert not path.parent.exists()


@pytest.mark.asyncio
async def test_identical_declarations_and_disabled_conflicts_are_supported(tmp_path):
    columns = {
        "name": {"type": "string", "max_length": 64},
        "id": {"type": "integer", "primary_key": True, "nullable": False},
    }
    for suffix, second, enabled in (("identical", columns, True), ("disabled", {}, False)):
        registry = await build_registry(project(tmp_path / f"{suffix}.sqlite", second, enabled=enabled))
        try:
            assert set(registry.tables) == {("primary", "items")}
            async with registry.engines["primary"].connect() as connection:
                names = await connection.run_sync(lambda conn: inspect(conn).get_table_names())
            assert names == ["items"]
        finally:
            await registry.dispose()
