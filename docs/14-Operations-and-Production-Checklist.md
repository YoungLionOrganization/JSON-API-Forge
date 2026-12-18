# Operations and Production Checklist

Operate Forge as an application platform: monitor health/readiness, DB pool saturation, latency, 429/503 rates, audit queue pressure, Redis availability and storage usage. Back up both business databases and the internal metadata database according to recovery requirements.

`/health` is a shallow process health endpoint. Detailed readiness can exercise dependencies and is protected by the operator token. Metrics are process-level operational information and should not reuse a project admin credential.

During deploys: migrate first, start validate-only runtime, check readiness, shift traffic, monitor errors, and retain a rollback plan for configuration plus schema changes.

## Recover a consistent deployment

Set a maximum acceptable data loss interval and recovery time before choosing the backup schedule. Record the UTC cutoff, application revision, migration versions, database identifiers, file roots and secret **version IDs** for each recovery point. Store encrypted backups separately from the deployment with restricted restore access, retention limits and a separately protected digest inventory.

### Capture one recovery point

1. Block writes at ingress. Drain requests, queues, uploads and background jobs, then stop every writer, including Editor and maintenance processes. Confirm there are no pending file moves. Keep writes paused until every snapshot has completed. Independent database snapshots alone do not establish a consistent point across stores.
2. Capture the internal metadata database and every project database. For SQLite use the SQLite backup API or the CLI's `.backup` into a fresh destination. Copying a live database file can omit its WAL. For PostgreSQL take a custom-format `pg_dump` per database and preserve required roles and grants separately. For other engines use their supported consistent backup procedure. Include any durable idempotency, authorization and audit state.
3. Copy the complete project trees, file data sources, local media roots and `EDITOR_ATTACHMENT_DIR` (default `data/editor-attachments`). Preserve relative names, ownership and access restrictions. Record SHA-256 per file, row counts and representative non-secret record IDs, attachment references and expected allowed and denied operations. Inventory configuration overrides and protect the corresponding secrets in a separate vault.
4. Verify the inventory and backup readability before resuming traffic. Reject incomplete sets. A digest stored beside a writable backup alone cannot establish authenticity.

### Rehearse and cut over

1. Restore into fresh isolated databases and empty directories. Disable outbound hooks, scheduled jobs, public ingress and production credentials. Verify backup authenticity first. Use the same application and schema versions. Resolve every database and filesystem path against the recovery environment.
2. For SQLite use `.restore` or the backup API into each fresh database, then require `PRAGMA integrity_check` to return only `ok` and `PRAGMA foreign_key_check` to return no rows. For PostgreSQL restore roles and grants under review and use `pg_restore --exit-on-error` against fresh databases. Restore files from the same cutoff and verify the complete relative path and digest inventory.
3. Start with `INTERNAL_SCHEMA_MODE=validate`. Compare row counts, record IDs, attachment references, project configuration and permissions. Sign in with a test account, download a referenced attachment, recompute its digest, and check both an allowed project and a denied one. Check readiness and audit events. Record elapsed time and the actual recovery point.
4. Before accepting traffic reconcile post-cutoff revocations, disabled accounts and external side effects. Invalidate restored sessions and rotate affected credentials under the operator's access policy. Prevent duplicate job or payment replay. Keep the old deployment isolated and read-only. If validation fails, discard the staging restore and retry from a verified complete set. After new writes, reconcile them before any rollback.

Run `python -m pytest -q tests/test_v050_editor_collaboration.py -k quiesced_sqlite_restore` for a disposable SQLite rehearsal. It restores a business row, Editor metadata, configuration, hooks and an attachment to a new root, moves the original offline and checks access after a fresh login. Repeat the exercise on actual storage engines and media roots before relying on a production backup.
