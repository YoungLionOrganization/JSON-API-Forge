# Credential Delegation, JWT and Operator Trust

Credential issuance is a privilege boundary. An API key may only delegate a subset of its roles/permissions/tenant/lifetime/rate budget unless it has the explicit high-trust `admin.credentials.delegate_any` capability. Issuing a credential for another subject requires impersonation authority.

Bootstrap is intentionally narrow: it exists to create the first durable administrative credential, not to become a permanent wildcard principal.

JWT can be local HS256 or external JWKS. Local project secrets are isolated per project when configured. External claim trust must be explicit. External key retrieval requires HTTPS and blocks private/link-local destinations by default; any insecure/private-network opt-in must be reviewed as an egress privilege. Process-wide operational telemetry uses `OPERATOR_TOKEN`, separate from project admin credentials.

### Signing key rotation

Projects sharing a JWKS endpoint and egress policy reuse the last successful fetch in a worker. Each verification applies its own `jwks_cache_ttl_seconds` (default 600) to the age of that response. A failed refresh never extends its lifetime. Once the keys expire for a caller, an outage or active refresh cooldown returns 503 for that caller. A successful rotation replaces the shared key set.

Publish the new key with a distinct `kid` before signing with it. Unknown IDs trigger a refresh subject to `jwks_refresh_interval_seconds` (default 5). Concurrent requests for the new ID wait for the same refresh within their individual timeouts. Known IDs can still use unexpired cached keys during the refresh. Allow for this cooldown during rollout. Replacing material under the same ID can require waiting for cache expiry.

The Prometheus counter `json_api_forge_jwks_refresh_total` counts one refresh per worker attempt. A validated response stored in the cache increments `outcome="success"`. Failed, invalid or cancelled fetches increment `outcome="failure"`. Cache hits, cooldown rejections and callers sharing the fetch add no counts. Transport retries belong to the same attempt. The counter has no URL, token or key ID labels.

### API key revocation across workers

Set `security.api_key_cache_ttl_seconds` to **0 on every worker** when requests must check the shared database on every authentication. Use a consistent database endpoint. A lookup that starts after revocation commits observes the disabled key. Database failures cannot fall back to cached authorization. The tradeoff is one database read per API key authentication.

With caching enabled (default 2 seconds, maximum 60), revocation clears the local project's cache. Other workers can reuse an earlier successful check until its TTL, measured from the start of the database lookup including pool wait and query time. Slow reads cannot extend the cache window. Revocation does not cancel requests that already started authentication or close established connections.

### Listing project API keys

`GET <prefix>/admin/api-keys` requires `admin.keys.list`. The existing
`items` field now contains at most 100 records by default. Clients that
previously assumed one response contained every key must follow
`next_cursor` until `has_more` is false. The last cursor is null.

Use `limit` (1–200), `enabled` (true or false) and `tenant_id` (exact match).
For example, start with `?limit=25&enabled=true`. If the response returns
`next_cursor` 81, request `?limit=25&enabled=true&cursor=81` next.
The query selects only this project's metadata in descending ID order.
Newer IDs do not shift subsequent pages. Filter changes during traversal
can affect membership, so restart to refresh the inventory.
