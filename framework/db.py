from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
    inspect,
)
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from .config import ColumnConfig, ProjectConfig, ResourceConfig
from .observability import measure_stage
from .operations import init_operation_idempotency

log = logging.getLogger("json_api_forge.db")


@dataclass
class DatabaseRegistry:
    engines: dict[str, AsyncEngine]
    metadata: dict[str, MetaData]
    tables: dict[tuple[str, str], Table]

    async def dispose(self) -> None:
        errors: list[Exception] = []
        for engine in self.engines.values():
            try:
                await engine.dispose()
            except Exception as exc:
                errors.append(exc)
        if errors:
            raise RuntimeError(f"Failed to dispose {len(errors)} database engine(s)") from errors[0]


def _column_type(spec: ColumnConfig):
    t = spec.type.lower()
    if t == "bigint":
        return BigInteger().with_variant(Integer(), "sqlite")
    if t in {"int", "integer"}:
        return Integer
    if t in {"float", "number", "double"}:
        return Float
    if t in {"bool", "boolean"}:
        return Boolean
    if t in {"text"}:
        return Text
    if t in {"datetime", "timestamp"}:
        return DateTime(timezone=True)
    if t in {"json", "object", "array"}:
        return JSON
    return String(spec.max_length or 255)


def _ensure_sqlite_dir(url: str) -> None:
    prefix = "sqlite+aiosqlite:///"
    if url.startswith(prefix):
        path = url[len(prefix) :]
        if path and path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)


def _engine_kwargs(db) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"echo": db.echo, "pool_pre_ping": db.pool_pre_ping}
    if db.isolation_level:
        kwargs["isolation_level"] = db.isolation_level
    if not db.url.startswith("sqlite"):
        kwargs.update(pool_size=db.pool_size, max_overflow=db.max_overflow, pool_timeout=db.pool_timeout, pool_recycle=db.pool_recycle)
    return kwargs


def build_declared_table(metadata: MetaData, resource: ResourceConfig) -> Table:
    cols: list[Column[Any]] = []
    for name, spec in resource.columns.items():
        kwargs: dict[str, Any] = {"nullable": spec.nullable, "primary_key": spec.primary_key, "unique": spec.unique, "index": spec.index}
        if spec.default is not None:
            kwargs["default"] = spec.default
        if spec.primary_key and spec.type.lower() in {"int", "integer", "bigint"}:
            kwargs["autoincrement"] = True
        cols.append(Column(name, _column_type(spec), **kwargs))
    if not cols:
        raise RuntimeError(f"Resource {resource.path!r} uses auto_create but has no columns")
    return Table(resource.table, metadata, *cols, extend_existing=True)


def _sqlite_identity_snapshot(conn, name: str) -> Table | None:
    # For a rowid table without indexes the column list alone proves the
    # identity. Avoid loading the full catalog and foreign key graph.
    if conn.exec_driver_sql("SELECT 1 FROM pragma_index_list(?) LIMIT 1", (name,)).scalar():
        return None
    columns = inspect(conn).get_columns(name)
    keys = [c for c in columns if c["primary_key"]]
    if len(keys) != 1 or not isinstance(keys[0]["type"], Integer):
        return None
    return Table(
        name,
        MetaData(),
        *(
            Column(c["name"], c["type"], primary_key=bool(c["primary_key"]), nullable=c["nullable"] and not c["primary_key"])
            for c in columns
        ),
    )


async def _reflect_table(engine: AsyncEngine, metadata: MetaData, table_name: str, *, identity_only: bool = False) -> Table:
    def sync_reflect(conn):
        if conn.dialect.name == "sqlite" and identity_only:
            snapshot = _sqlite_identity_snapshot(conn, table_name)
            if snapshot is not None:
                return snapshot
        metadata.reflect(bind=conn, only=[table_name])
        table = metadata.tables[table_name]
        if conn.dialect.name == "sqlite" and len(table.primary_key) == 1:
            key = next(iter(table.primary_key))
            # SQLite reports rowid aliases as nullable. INT, BIGINT and inline
            # INTEGER PRIMARY KEY DESC instead have a separate primary index.
            if key.nullable and isinstance(key.type, Integer):
                rowid_alias = conn.exec_driver_sql(
                    "SELECT NOT EXISTS (SELECT 1 FROM pragma_index_list(?) WHERE origin = 'pk')",
                    (table_name,),
                ).scalar()
                if rowid_alias:
                    key.nullable = False
        return table

    try:
        async with engine.connect() as conn:
            return await conn.run_sync(sync_reflect)
    except Exception as exc:
        raise RuntimeError(f"Could not reflect database table {table_name!r}") from exc


def _validate_identity(resource: ResourceConfig, table: Table) -> None:
    key = table.c[resource.primary_key]
    label = f"Resource {resource.path!r} primary_key {key.name!r}"
    if key.nullable:
        raise RuntimeError(f"{label} is nullable; require NOT NULL")
    unique = (
        (key.primary_key and len(table.primary_key) == 1)
        or any(isinstance(c, UniqueConstraint) and len(c.columns) == 1 and c.columns.contains_column(key) for c in table.constraints)
        or any(
            idx.unique
            and len(idx.expressions) == 1
            and idx.expressions[0] is key
            and not any(option.endswith("_where") for option in idx.dialect_kwargs)
            for idx in table.indexes
        )
    )
    if not unique:
        raise RuntimeError(f"{label} requires an unconditional single-column unique key")

    if resource.auto_create:
        missing = set(resource.columns) - set(table.c.keys())
        if missing:
            raise RuntimeError(f"Resource {resource.path!r} missing declared columns: {sorted(missing)}")

    fields = {"primary_key": key}
    if resource.pagination_mode == "cursor" and resource.cursor_field:
        fields["cursor_field"] = table.c[resource.cursor_field]
    for role, column in fields.items():
        if not isinstance(column.type, (Integer, String, Date, DateTime, Numeric, Uuid)):
            raise RuntimeError(f"Resource {resource.path!r} {role} {column.name!r} has unsupported type {column.type}")

        if resource.auto_create and column.name in resource.columns:
            declared = _column_type(resource.columns[column.name])
            expected = declared() if isinstance(declared, type) else declared
            if column.type.python_type != expected.python_type:
                raise RuntimeError(f"Resource {resource.path!r} {role} {column.name!r} type {column.type} differs from declared {expected}")


def validate_resource_contract(resource: ResourceConfig, table: Table) -> None:
    fields = set(table.c.keys())
    references = {
        "primary_key": [resource.primary_key],
        "allowed_filters": resource.allowed_filters,
        "search_fields": resource.search_fields,
        "allowed_sort": resource.allowed_sort,
        "hidden_fields": resource.hidden_fields,
        "readable_fields": resource.readable_fields or [],
        "writable_fields": resource.writable_fields or [],
    }
    for name, value in (
        ("tenant_field", resource.tenant_field),
        ("owner_field", resource.owner_field),
        ("soft_delete_field", resource.soft_delete_field),
        ("cursor_field", resource.cursor_field),
    ):
        if value:
            references[name] = [value]
    missing = {name: sorted(set(values) - fields) for name, values in references.items() if set(values) - fields}
    if missing:
        raise RuntimeError(f"Resource {resource.path!r} references missing database columns: {missing}")
    protected = {
        value for value in (resource.primary_key, resource.tenant_field, resource.owner_field, resource.soft_delete_field) if value
    }
    if resource.writable_fields is not None:
        unsafe = protected & set(resource.writable_fields)
        if unsafe:
            raise RuntimeError(f"Resource {resource.path!r} exposes protected policy fields as writable: {sorted(unsafe)}")
    if resource.owner_actions and not resource.owner_field:
        raise RuntimeError(f"Resource {resource.path!r} defines owner_actions without owner_field")
    if resource.default_limit > resource.max_limit:
        raise RuntimeError(f"Resource {resource.path!r} default_limit may not exceed max_limit")


_ROLLBACK_DISPOSE_TIMEOUT = 10.0


async def _rollback_registry(engines: dict[str, AsyncEngine]) -> None:
    async def dispose_engine(engine: AsyncEngine) -> None:
        try:
            await asyncio.wait_for(engine.dispose(), timeout=_ROLLBACK_DISPOSE_TIMEOUT)
        except (Exception, asyncio.CancelledError):
            log.exception("Failed to dispose database engine during registry rollback")

    # Independent engines are disposed concurrently, so one slow engine does
    # not consume the cleanup budget of every other database.
    await asyncio.gather(*(dispose_engine(engine) for engine in engines.values()))


async def build_registry(project: ProjectConfig) -> DatabaseRegistry:
    # Feature packs and programmatic changes can follow initial validation.
    project.validate_shared_tables()
    for resource in project.resources:
        if resource.enabled and resource.auto_create and not resource.columns:
            database = project.databases.get(resource.database)
            if database is not None and database.support_schema_mode == "create":
                raise RuntimeError(f"Resource {resource.path!r} uses auto_create but has no columns")
    engines = {}
    metadata_map = {}
    tables = {}
    reflected = {}
    try:
        for alias, db in project.databases.items():
            _ensure_sqlite_dir(db.url)
            engines[alias] = create_async_engine(db.url, **_engine_kwargs(db))
            metadata_map[alias] = MetaData()
        idempotent_aliases = {op.database for op in project.operations if op.idempotency}
        for alias in idempotent_aliases:
            if alias not in engines:
                raise RuntimeError(f"Unknown database alias {alias!r} in idempotent operation")
            await init_operation_idempotency(engines[alias], mode=project.databases[alias].support_schema_mode)
        for resource in project.resources:
            if not resource.enabled:
                continue
            if resource.database not in engines:
                raise RuntimeError(f"Unknown database alias {resource.database!r} in resource {resource.path!r}")
            engine = engines[resource.database]
            metadata = metadata_map[resource.database]
            db_cfg = project.databases[resource.database]
            key = (resource.database, resource.table)
            if resource.auto_create and db_cfg.support_schema_mode == "create" and key not in tables:
                table = build_declared_table(metadata, resource)
                with measure_stage(project.slug, "sql_schema_setup"):
                    async with engine.begin() as conn:
                        # Checking all accumulated tables for each resource causes
                        # quadratic startup round trips to a remote database.
                        await conn.run_sync(partial(metadata.create_all, tables=[table]))
                # create_all leaves existing tables untouched. Keep declared
                # defaults for writes, but check identity against the database.
                with measure_stage(project.slug, "sql_reflection"):
                    reflected[key] = await _reflect_table(engine, MetaData(), resource.table, identity_only=True)
            elif key in tables:
                table = tables[key]
            else:
                with measure_stage(project.slug, "sql_reflection"):
                    table = await _reflect_table(engine, metadata, resource.table)
            validate_resource_contract(resource, table)
            actual = reflected.get(key, table)
            if actual is not table:
                validate_resource_contract(resource, actual)
            _validate_identity(resource, actual)
            tables[key] = table
        return DatabaseRegistry(engines=engines, metadata=metadata_map, tables=tables)
    except (Exception, asyncio.CancelledError):
        cleanup = asyncio.create_task(_rollback_registry(engines))
        cancelled_during_cleanup = False
        # A second cancellation must not abandon disposal of owned engines.
        while not cleanup.done():
            try:
                await asyncio.shield(cleanup)
            except asyncio.CancelledError:
                cancelled_during_cleanup = True
        cleanup.result()
        if cancelled_during_cleanup:
            raise asyncio.CancelledError from None
        raise
