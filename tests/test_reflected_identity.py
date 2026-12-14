import sqlite3
from contextlib import closing

import pytest

from framework.config import ProjectConfig
from framework.db import build_registry


def project(tmp_path, ddl, **options):
    path = tmp_path / "identity.db"
    with closing(sqlite3.connect(path)) as connection:
        connection.executescript(ddl)
    return ProjectConfig.model_validate(
        {
            "slug": "identity",
            "name": "Identity",
            "databases": {"primary": {"url": f"sqlite+aiosqlite:///{path}"}},
            "resources": [{"path": "items", "table": "items", **options}],
        }
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("definition", "reason"),
    [
        ("id INTEGER NOT NULL", "unique"),
        ("id TEXT UNIQUE", "nullable"),
        ("id TEXT PRIMARY KEY", "nullable"),
        ("id INTEGER PRIMARY KEY DESC", "nullable"),
        ("id INTEGER NOT NULL, scope TEXT NOT NULL, PRIMARY KEY(id, scope)", "unique"),
        ("id INTEGER NOT NULL); CREATE UNIQUE INDEX limited ON items(id) WHERE id > 0; --", "unique"),
        ("id BLOB PRIMARY KEY NOT NULL", "type"),
    ],
)
async def test_unsafe_identity(tmp_path, definition, reason):
    config = project(tmp_path, f"CREATE TABLE items({definition});")
    with pytest.raises(RuntimeError, match=f"items.*primary_key.*{reason}"):
        registry = await build_registry(config)
        await registry.dispose()


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["JSON", "BLOB", "BOOLEAN"])
async def test_unorderable_cursor(tmp_path, kind):
    config = project(
        tmp_path, f"CREATE TABLE items(id INTEGER PRIMARY KEY, position {kind});", pagination_mode="cursor", cursor_field="position"
    )
    with pytest.raises(RuntimeError, match="items.*cursor_field.*type"):
        registry = await build_registry(config)
        await registry.dispose()


@pytest.mark.asyncio
@pytest.mark.parametrize("key", ["INTEGER PRIMARY KEY", "TEXT UNIQUE NOT NULL", "INTEGER NOT NULL"])
async def test_nullable_secondary_cursor_with_unique_identity(tmp_path, key):
    ddl = f"CREATE TABLE items(id {key}, position DATETIME);"
    if key == "INTEGER NOT NULL":
        ddl += "CREATE UNIQUE INDEX identity_idx ON items(id);"
    registry = await build_registry(project(tmp_path, ddl, pagination_mode="cursor", cursor_field="position"))
    await registry.dispose()


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["create", "validate"])
@pytest.mark.parametrize(
    ("ddl", "reason"),
    [
        ("id INTEGER NOT NULL, title TEXT", "unique"),
        ("id INTEGER PRIMARY KEY", "title"),
        ("id TEXT PRIMARY KEY NOT NULL, title TEXT", "id.*type"),
    ],
)
async def test_existing_auto_create_table_cannot_hide_identity_drift(tmp_path, mode, ddl, reason):
    config = project(
        tmp_path,
        f"CREATE TABLE items({ddl});",
        auto_create=True,
        columns={"id": {"type": "integer", "primary_key": True, "nullable": False}, "title": {"type": "text"}},
    )
    config.databases["primary"].support_schema_mode = mode
    before = (tmp_path / "identity.db").read_bytes()
    with pytest.raises(RuntimeError, match=f"items.*{reason}"):
        registry = await build_registry(config)
        await registry.dispose()
    assert (tmp_path / "identity.db").read_bytes() == before
