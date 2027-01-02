# Editor control plane and team workspace

The Qt Editor connects to the separately protected management surface at `/__forge/editor/v1`. The surface is absent unless `EDITOR_API_ENABLED=true`. Application API keys, project bootstrap keys, JWTs and `OPERATOR_TOKEN` cannot authenticate it.

## Secure first-time setup

```bash
forge init --editor --production
forge migrate
```

`EDITOR_TOKEN` is a one-time founder-setup secret. The founder creates an account through `POST /setup/founder`; after that transaction commits, the same setup secret cannot create another founder. Immediately set `EDITOR_SETUP_ENABLED=false`, remove `EDITOR_TOKEN` from the process environment and restart. Worker access uses short-lived `Authorization: Bearer jfe_session_…` sessions. Session tokens are stored only as SHA-256 hashes, have absolute and idle expiry, are bound to the client user-agent by default, and are revoked when a member is disabled. The desktop Editor keeps the session in memory and never writes a password or session token to its settings file.

The pre-v0.5 shared `X-Forge-Editor-Token` behavior exists only behind `EDITOR_LEGACY_TOKEN_ENABLED=true` for local migration tests. It is rejected when `APP_ENV=production`.

At minimum, configure:

```dotenv
EDITOR_API_ENABLED=true
EDITOR_TOKEN=<random one-time setup secret, 32+ characters>
EDITOR_SETUP_ENABLED=true
EDITOR_REQUIRE_HTTPS=true
EDITOR_ALLOWED_IPS=10.20.0.0/16,2001:db8:1234::/48
EDITOR_TRUSTED_PROXY_CIDRS=10.0.0.0/8
EDITOR_TRUSTED_HOSTS=forge-admin.example.com
EDITOR_LEGACY_TOKEN_ENABLED=false
EDITOR_ALLOW_CREATE_PROJECTS=false
EDITOR_ALLOW_HOOKS=false
EDITOR_ALLOW_GRAPHS=true
EDITOR_ALLOWED_PROJECTS=Billing API,Internal Portal
EDITOR_CALL_ICE_SERVERS_JSON=[{"urls":"turns:turn.example.com:5349","username":"short-lived-user","credential":"short-lived-secret"}]
```

Forwarded protocol and client-IP headers are honored only when the direct peer belongs to `EDITOR_TRUSTED_PROXY_CIDRS`. The Host header must match `EDITOR_TRUSTED_HOSTS`. The default IP and Host policies allow loopback only. Production startup refuses a weak secret while setup is enabled, disabled HTTPS policy, or legacy shared-token mode. Once setup is disabled, `forge doctor` warns if the now-unused setup secret is still present.

## Ranks, roles and founder restrictions

The support schema seeds immutable `Founder`, `Administrator`, `Developer`, `Analyst`, `Collaborator` and `Viewer` roles. The founder can create lower custom roles with:

- an integer rank;
- explicit permissions;
- document allow/deny globs;
- database alias/table allow globs;
- global or project-specific memberships.

A role manager cannot create a role at or above their own rank, grant a permission they do not hold, or widen their own document/database scope. Delegated wildcard scopes must exactly match a wildcard the manager already holds; literal child paths may be contained by a parent glob. Every delegated role must also preserve all document-deny patterns inherited by the manager. This prevents glob characters or an omitted deny rule from widening delegated authority.

The founder account cannot be disabled, deleted or reassigned through the remote API. New workers receive exact-format, single-use, expiring invitation tokens and choose their own passwords; an administrator never needs to know a worker password. Each invitation records a fingerprint of every assigned role. Updating a custom role or changing/disabling its issuing member revokes pending invitations, and registration rechecks that the active issuer still has global invitation authority before doing password hashing.

Every project, document and database request resolves access again from current memberships. A UI control being disabled is never treated as authorization. `hooks/*.py` additionally requires both the server-wide `EDITOR_ALLOW_HOOKS=true` policy and `documents.hooks.write`; graph writes similarly require the graph policy and permission.

## Database explorer

The Editor database browser does not accept SQL. It exposes metadata and bounded, read-only `SELECT` pagination for declared Forge resources. Resource `hidden_fields` are never returned and `readable_fields` remains authoritative. Support/undeclared tables stay invisible unless `EDITOR_DATABASE_EXPOSE_UNDECLARED=true` **and** the role has `databases.undeclared.read`. Responses cap row counts, offsets, cell sizes, nested JSON depth and binary previews.

## Team profiles, areas, notes and files

Authenticated members have server-side profiles and can use:

- open project areas visible to every authorized project member;
- restricted areas gated by rank and/or role;
- bounded messages and announcements;
- open, restricted or private notes;
- attachment uploads stored outside application configuration with random storage names and SHA-256 metadata;
- an Editor audit stream for sensitive management actions.

Visible-area members can list attachment metadata, but the random server storage name is never exposed. Attachments are always downloaded through the authorized endpoint with attachment disposition and `nosniff`. The configured attachment root may not be a symlink. Do not place it under a public web root.

## Voice and video

Calls use a self-contained WebRTC client. Media is DTLS-SRTP peer-to-peer; Forge stores no audio or video. The server provides only short-lived, single-use call tickets and bounded SDP/ICE signaling. Tickets arrive at the page in the URL fragment, which is not sent with the HTTP request, and the page immediately removes that fragment from browser history. The WebSocket then carries the exact-format ticket in its `Sec-WebSocket-Protocol` offer alongside `forge-call-v1`; query-string tickets are rejected so access logs and proxy request targets cannot capture them. A nonce-based Content Security Policy and a call-only camera/microphone Permissions Policy protect the client.

Call signaling is database-backed so participants connected to different application workers can exchange signals. Raw signaling frames are capped before JSON parsing, non-text/invalid frames are policy-closed, and Uvicorn applies a 1 MiB protocol ceiling. `EDITOR_CALL_ICE_SERVERS_JSON` accepts only a bounded list of `stun:`, `turn:` and `turns:` URLs with optional string credentials. For reliable internet calls, deploy an organization-controlled TURN service, prefer short-lived credentials, and keep the management hostname on HTTPS/WSS. Passenger/WSGI hosting cannot provide WebSockets; calls require a native ASGI process or a separate ASGI management deployment.

## Concurrent and hostile edits

Documents are limited to `app.json`, direct `config/*.json`, separately enabled `graphs/*.forgegraph.json`, and separately enabled `hooks/*.py`. `.env`, secrets, arbitrary source paths, traversal segments and symlinks are rejected. A save must provide the exact current SHA-256 revision. The server then:

1. takes an in-process lock and a cross-process file lock;
2. rejects symlinked control directories/documents;
3. copies only allowlisted control files into a staging directory;
4. validates the complete staged project;
5. writes and `fsync`s a temporary file;
6. atomically replaces the live document and `fsync`s its directory.

The save worker checks JSON objects before staging, including graph documents. Duplicate decoded member names, nonfinite numbers and more than 64 nested containers return HTTP 422. Invalid JSON or project configuration never overwrites the live document. File locks cover workers sharing one filesystem; clustered hosts still need shared configuration storage or a single designated management writer.

## Deployment boundary

Expose the prefix on a private administration hostname or VPN, terminate TLS at a trusted reverse proxy, keep the application IP allowlist **and** an edge firewall policy, and run `forge doctor --production`. Never publish the management prefix directly to the internet with an empty IP policy. Keep remote hook editing off unless every holder of that permission is trusted to execute code as the Forge process account.

### Message history

`GET /__forge/editor/v1/areas/{area_id}/messages` returns the latest 1–200 messages
(default 100). Each page is ordered by ascending creation time and then ID.
When `has_more` is true, pass `next_cursor` as the next request's `cursor` and
prepend that older page. The last page returns `next_cursor: null`.
Treat the cursor as opaque and keep it scoped to the same area. Every page
checks current membership. A missing or foreign anchor returns 410. Refresh
the latest page before continuing. The legacy exclusive timestamp filter
`before` remains supported. Combining it with `cursor` returns 422.
Paging uses live data and provides no snapshot guarantee.

### Concurrent member changes

Each record from `GET /__forge/editor/v1/members` contains a `membership_revision`
for that member's active state, assigned roles, ranks and project scopes.
Send that value as `expected_revision` in the JSON body of
`PUT /__forge/editor/v1/members/{user_id}`. On HTTP 409 reload the member and
review the intervening changes before submitting again. Legacy requests that
omit the revision remain unconditional. Updates still require management
permission and must satisfy rank and delegation rules. The Founder account
cannot be disabled or reassigned, even if a caller supplies the current
revision. These changes return 403 and leave the membership unchanged.

### Sign-in attempt retention

Workers share failed sign-in counters in the internal database. Each recorded
failure removes up to 128 rows whose `EDITOR_LOGIN_WINDOW_SECONDS` window
has elapsed and whose lock has ended. Active locks survive cleanup even
when `EDITOR_LOGIN_LOCK_SECONDS` exceeds the counting window. Successful
sign-in clears the corresponding counter. Cleanup runs with failed attempts,
so idle installations can retain expired rows. This limits work per write and
does not cap the number of distinct active counters.

The Prometheus counter `json_api_forge_editor_login_total` uses three fixed
outcomes. `failed` counts recorded failures, `blocked` counts lockout refusals,
and `expired` counts removed rows. No usernames or addresses are labels.
New databases index `window_started_at`. For older installations, review the
query plan and provision that index through normal database maintenance.

### Conditional document writes

Send `X-Forge-Conflict-Format: revision-v1` on a document PUT to opt into structured revision conflicts. A stale `expected_sha256` returns HTTP 409 with `detail.code` set to `document_revision_conflict`. When the file still exists and the caller has read access, `detail.current_sha256` identifies the bytes checked under the project lock. A missing digest can indicate either deletion or limited access. No document content is returned. Clients without this header keep the existing text error. Other 409 errors retain their own meaning.

Keep your draft, fetch the latest document and review both changes against the original. Only submit a new PUT after review, using the digest from the fresh GET. The conflict digest can already be stale.

### Active account sessions

Session creation rechecks the account under a database lock. If the password changed or the account was disabled during login, the server returns 401 and issues no session.

Use `GET /__forge/editor/v1/auth/sessions` with a bearer session to list your active sessions, newest first. Each item in `sessions` has an opaque `id`, `user_id`, a `current` flag, and UTC timestamps for creation, last activity (updated at most once per minute), absolute expiry and idle expiry. The response disables caching. Use `limit` (1–200, default 50), `offset` (0–1,000,000) and `has_more`. Refresh before making a selection if sessions changed while paging.

Send `DELETE /__forge/editor/v1/auth/sessions/{id}` to revoke that session, including the current one. Success returns 204 and records a `session.revoke` audit event against the account. Subsequent authentication with that session fails. Missing, expired, already revoked and out-of-scope IDs return 404. The Founder can pass the `user_id` query parameter to any session management operation to manage another account. Other accounts receive 403 for cross-account requests. Legacy token access is excluded.

Send `POST /__forge/editor/v1/auth/sessions/revoke-all` to revoke every active session for your account, including the caller. The Founder can specify `?user_id=...` to revoke sessions for one other account while remaining signed in. This operation covers all pages and returns 204 after committing the update and one `session.revoke_all` audit event together. It returns 404 if the target has no active sessions. It does not cancel requests already authenticated or block new logins. Check the inventory before retrying after an uncertain response to avoid revoking a new session.

### Member password recovery

Only the Founder can issue a code for an active, non-Founder account. Legacy credentials and delegated roles cannot issue codes. Verify the member's identity through an independent channel first. For suspected compromise, contain access immediately by disabling the member or revoking sessions. Review outstanding access, including live calls and previously accepted invitations. Issuing a code alone does not block login. Re-enable a disabled member only when ready to recover.

1. With the Founder's bearer session, send `POST /__forge/editor/v1/members/{user_id}/password-recovery`. The 201 response has `Cache-Control: no-store` and contains `recovery_token` and `expires_in` (900 seconds). The server stores only a token digest. Reissuing a code or disabling the member invalidates the previous code.
2. Deliver the code privately over a verified secure channel. Never put it in a URL, log, ticket or chat history. The member sends `POST /__forge/editor/v1/auth/recovery/complete` over HTTPS with an `application/json` body containing exactly two strings, `recovery_token` and `new_password`. The 4096-byte request limit and normal password policy apply. Each worker limits issuance per Founder and completion attempts per effective client IP to ten per minute.
3. A 204 response confirms that the code was consumed, the password changed and all account sessions, unused call tickets and outstanding invitations created by this member were revoked together. Sign in normally. Existing login throttles still apply. Already authenticated requests and connected calls can continue. Invalid, expired and consumed codes return 401. After a lost response, try signing in with the new password before requesting another code.

Check the `password_recovery.issue` and `password_recovery.complete` audit events for actor, target, request ID and time. Each event commits with its operation. Founder recovery is outside this flow. Protect the Founder credentials with a separate organizational custody procedure.

Before upgrading, stop writers, back up the internal database and review all pending migrations. Run `forge migrate` with the deployment configuration to add `_forge_editor_password_recoveries` before starting workers in validate mode. For rollback, stop issuance and allow pending codes to expire. Older workers ignore this additive table. Preserve committed password changes and revocations when reverting application code. Restoring older credential data can reactivate superseded access.
