# Database Schema Lifecycle and Migrations

Development may use create/auto-create behavior for convenience. Production should separate schema change from normal request-serving startup.

`forge migrate` creates required Forge support objects and configured auto-create resource tables. After migration, select validate mode so startup verifies required support structures instead of silently performing DDL. Application data migrations that transform existing business data remain operator/domain responsibility.

Back up before destructive schema changes, make migrations repeatable where possible, and exercise forward/rollback procedures against production-like databases.

A successful create-if-missing operation does not prove an existing table
matches the declaration. For auto-created resources, startup checks the
actual identity and active cursor types and verifies that declared columns
exist in both create and validate modes. A mismatch stops registration
without altering the existing table. Use an operator-reviewed migration.
Non-key type, length, default and index drift still require independent checks.

Enabled auto-create resources that share a database alias and table must
agree on column names, types, constraints and defaults, in any order. They
can have different permissions and projections. The diagnostic names the
conflicting columns without printing their defaults. In create mode the
registry checks for empty declarations before allocating any engines, so
a later empty resource cannot leave an earlier table behind.
