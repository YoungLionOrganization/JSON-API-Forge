# Known Limitations

JSON API Forge v0.4.x is an **Alpha hardening line**, not an unconditional production certification.

Important limits include: feature packs are primitives rather than complete products; realtime is best-effort; SQL idempotency cannot make external systems exactly-once; media is local-filesystem only; file data sources are not distributed databases; egress validation does not replace network controls; declarative SQL is trusted server configuration; memory backends are process-local; short API-key auth caching creates a bounded cross-worker revocation window; Passenger is not ideal for sustained realtime traffic; schema auto-creation is not a full migration platform; audit storage is not an immutable compliance ledger.

For API-key revocation, [check the shared database on every worker](docs/35-Credential-Delegation-JWT-and-Operator-Trust.md#api-key-revocation-across-workers) by setting `security.api_key_cache_ttl_seconds` to `0`. A positive TTL allows another worker to accept its cached authorization until expiry. Use a consistent database endpoint because replica lag can extend the observed delay. Revocation does not terminate established connections.

See `docs/41-Known-Limits-and-Non-Goals.md` for engineering detail and mitigations.
