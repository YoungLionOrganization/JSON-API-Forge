# Database Schema Lifecycle and Migrations

Development may use create/auto-create behavior for convenience. Production should separate schema change from normal request-serving startup.

`forge migrate` creates required Forge support objects and configured auto-create resource tables. After migration, select validate mode so startup verifies required support structures instead of silently performing DDL. Application data migrations that transform existing business data remain operator/domain responsibility.

Back up before destructive schema changes, make migrations repeatable where possible, and exercise forward/rollback procedures against production-like databases.

Enabled auto-create resources targeting the same database alias and table must declare identical column definitions (column order is immaterial). Conflicting types, constraints, defaults or missing columns fail before engine allocation, support-schema initialization, or DDL. Resource-specific permissions, projections and filters can still differ. Disabled resources and databases in validate-only mode do not participate in the auto-create declaration check.
