# Databases

Forge uses SQLAlchemy async engines. SQLite is useful for development/small deployments; PostgreSQL is the primary integration target; MySQL/MariaDB is supported through asyncmy configuration.

Each SQL resource names a configured database alias and table. Columns declare types, nullability, keys, uniqueness and indexes. Generic CRUD uses bound values and declarative allowlists for writable/filter/sort fields.

`auto_create` is convenient during development but is not a substitute for a controlled production migration process. v0.4 adds explicit `forge migrate` plus schema create/validate modes. In production, migrate explicitly, then prefer validation rather than routine runtime DDL.

The internal metadata database has separate pool settings from project databases. Operation idempotency support belongs to the operation's business database so the ledger and protected side effects can commit/rollback atomically.

## Reflected resource identity

At startup the configured `primary_key` must identify one row by itself.
Use a non-null single-column primary key or an unconditional single-column
unique constraint or index with `NOT NULL`. A partial index or one member of
a composite key does not suffice. For SQLite, an INTEGER PRIMARY KEY rowid
alias works directly. Declare text primary keys explicitly NOT NULL.

Use integer, numeric, string, date, datetime or UUID columns for identity
and cursor ordering. Cursor pagination permits duplicate and null secondary
values. It sorts nulls first and breaks ties by ascending identity. Changing
rows between requests can still change page membership. Migrate incompatible
tables before enabling reflection. Startup does not rewrite existing data.

## Shared tables

Within a project, enabled `auto_create` resources targeting the same database
alias and table must declare the same columns, types, defaults and constraints.
Different paths, permissions and visibility policies are allowed. Compare the
two resource paths in the configuration error and reconcile their declarations
before migrating. Validation runs again before registry startup to catch late
changes. This check cannot detect two different aliases pointing to one database.
