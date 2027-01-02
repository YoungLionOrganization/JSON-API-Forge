# Python SDK contract — v0.5.2

Package name: `json-api-forge-client`

Import name: `json_api_forge`

Python: 3.10–3.14
Wheel: pure Python, `py3-none-any`

The SDK and the Forge server are separate distributions. Install the server from `main`; install this client from `python-library`. The branch workflow verifies their integration by checking out both branches into separate directories.

## Public clients

- `ForgeClient` / `AsyncForgeClient`: health, metadata, CRUD, declared operations and a bounded general request API.
- `ForgeCluster` / `AsyncForgeCluster`: rendezvous or ordered routing, circuit breakers, endpoint health and bounded bulk execution.
- `EditorControlPlaneClient` / `AsyncEditorControlPlaneClient`: account/team administration, scoped editing, database browsing and collaboration.

All response objects expose the decoded data, HTTP status, server request ID, idempotent replay marker and cache status. Transport, HTTP, response-size, session and cluster failures use typed exceptions.

## Application credentials

`ForgeClient`, `AsyncForgeClient` and `ForgeEndpoint` accept either
`api_key=...` or `bearer_token=...`. Omit both for anonymous requests.
Pass just the token value. The SDK adds the Bearer scheme. Set credentials
on each cluster endpoint to keep them scoped to its origin. A custom client
factory must apply the appropriate endpoint credentials itself.

An otherwise anonymous client can still pass one `Authorization: Bearer ...`
header for a single request. Avoid request-level credentials on clusters
because the same headers follow a request across failover. The SDK rejects
mixed credentials, duplicate authorization fields regardless of case,
non-Bearer schemes, `Cookie` and `Proxy-Authorization`. Use the Editor client
for setup tokens and session management. Applications that previously sent
multiple credentials must select one before calling the SDK.

The SDK reserves `X-API-Key`, `X-Request-ID`, `Idempotency-Key`, `Host`,
`Connection`, `Content-Length`, `Transfer-Encoding` and `Accept-Encoding`.
Use `request_id` and `idempotency_key` for their respective fields.

## JSON request bodies

Omit `json_body` on `ForgeClient.request` and `AsyncForgeClient.request` to send no JSON body. Pass `json_body=None` to send the four bytes `null` with `Content-Type: application/json` or the media type you supply. An empty dictionary, `False` and `0` send `{}`, `false` and `0` respectively.

Earlier clients treated explicit `None` as omission. Wrappers that use `None` to mean “no payload” should leave the keyword out. Always omit it for multipart uploads. Combining `files` with any explicit JSON value raises `ValueError` before the request is sent.

## HTTP connection limits

Pass the same immutable options to the sync or async application and
control-plane clients. Each client has a separate pool.

```python
from json_api_forge import ForgeClient, TransportOptions

limits = TransportOptions(max_connections=8, max_keepalive_connections=2, pool_timeout=0.5)
with ForgeClient("https://forge.example.org", transport_options=limits) as client:
    status = client.health()
```

The default is 100 total connections and up to 20 idle connections, capped
at the total. Set the idle limit to zero to disable reuse. Pool waits use
the shorter of the attempt timeout and the optional pool timeout in seconds
(positive, up to 900). Exhaustion raises `ForgeTransportError` with an
HTTPX `PoolTimeout` cause. The existing retry policy still applies.
A custom `transport` owns its own pool, so passing both settings is an error.

## Private certificate authorities and mutual TLS

For a private HTTPS endpoint, pass PEM file paths in `TransportOptions` to
either application or control-plane client. A supplied CA bundle replaces
the default trust roots for that client. Hostname and chain checks stay on.
Omit both client files for server-only TLS. Omit `ca_file` to keep the SDK's
default public roots while presenting a client certificate.

```python
from json_api_forge import ForgeClient, TransportOptions

tls = TransportOptions(
    ca_file="/etc/forge/company-ca.pem",
    client_cert_file="/etc/forge/client-chain.pem",
    client_key_file="/etc/forge/client-key.pem",
)
with ForgeClient("https://forge.example.org", transport_options=tls) as client:
    status = client.health()
```

Keep the private key outside the repository and restrict read access to the
service account. This interface accepts a separate unencrypted PEM key and
a certificate chain. It never prompts for a password. Create a new client
after rotating files. TLS options reject plain HTTP and custom transports.
Use separate clients for different trust domains. A client certificate
authenticates the TLS connection and grants no Forge permissions by itself.

## Streaming a GET response

Use `stream_bytes` with a relative path for a single GET. It returns response
metadata and a byte iterator inside a context manager. Supply a SHA-256
hex digest from a trusted source when available. This method enforces the
client's response ceiling and accepts an optional `max_response_bytes`.

```python
with client.stream_bytes("exports/current", expected_sha256=trusted_digest, expected_size=trusted_byte_count) as response:
    for chunk in response.data:
        staging_file.write(chunk)
```

With `AsyncForgeClient`, use `async with` and `async for`. Consume all chunks
before publishing staged output. At the end of iteration, a length or
digest mismatch raises `ForgeIntegrityError`. Early exit and cancellation
release the response without verifying unread bytes. Discard partial output.
The stream rejects redirects and non-identity encodings and never retries.
A configured total timeout includes time spent by the consumer between reads.
HTTP errors expose status and request ID without collecting the error body.

## Response limits

Both application clients accept integer byte counts from 1 KiB through
`max_response_bytes_ceiling` (64 MiB by default, at most 1 GiB).
`max_response_bytes` defaults to 8 MiB. Passing `None` on a request uses the
client default. Larger requests require an explicit ceiling at construction.
Values previously coerced from strings, floats or booleans now raise
`TypeError`. Out-of-range integers raise `ValueError` before transport.

Control-plane JSON responses retain the 8 MiB default with a 64 MiB ceiling.
The separate `max_attachment_bytes` setting accepts 1 KiB through 512 MiB
(default 25 MiB). Raising it only increases the file transfer allowance.

## Control-plane authentication

Login, founder setup and invitation registration now keep the active session until a valid response replaces it. Other requests still use the prior account during sign-in and after failure. Call `clear_session()` before switching accounts if this is undesirable. Authentication attempts omit the previous bearer. A later attempt, explicit session replacement or clear invalidates pending authentication.

Both clients require the v1 response fields from main. The exact `jfe_session_` token, `Bearer` token type, positive integer `expires_in` and nonempty profile object must all be present. Update custom servers or test doubles that returned a bare token. Malformed decoded payloads raise `ForgeSessionError`. The returned object omits `access_token`.

The synchronous client snapshots credentials and their revision together under a lock. No session lock is held during HTTP I/O. A late logout or authenticated 401 can clear only the session it used. Sharing a client still means sharing one active account. Use separate clients for independent users, require a thread-safe transport and finish all requests before closing. Keep async clients on one event loop.

An authenticated HTTP 401 raises `ForgeSessionExpired`, which can be caught
as either `ForgeHTTPError` or `ForgeSessionError`. Catch the specific type
first if you handle them differently. The error describes the session used
by that request. A newer login remains active. Check `client.has_session`
before prompting for sign-in and review any interrupted write before retrying.
A forbidden operation (403) or a failed login (401) still raises
`ForgeHTTPError` and leaves an existing session in place.

## Active Editor sessions

Both clients support `sessions(limit=50, offset=0)` for a single page of active sessions. Use limits from 1 to 200 and offsets from 0 to 1,000,000. The result contains `sessions` and `has_more`. Pass the selected record’s opaque `id` to `revoke_session(session_id)`. Never pass the bearer token. The server decides whether either method can target another account through `user_id`.

Revoking a session identified as current by this client’s inventory clears its credentials on HTTP 204. If this client has not observed the current ID, use `logout()` to sign out locally and remotely. A 401 after external revocation or account deactivation clears only the session used for that request. A 403 preserves it. Older servers can return 404 for these methods.

Call `revoke_all_sessions()` to sign out every device on your account. On HTTP 204 the client clears the credentials it used, preserving any replacement session. For a different account, the Founder can use `revoke_all_sessions(user_id=member_id)`. An explicit ID preserves local credentials because the client cannot infer their owner. Omit the ID for your own account. A subsequent authenticated 401 also clears stale credentials. Check the inventory before retrying an uncertain result because a new login may have occurred.

## Conditional document saves

Both clients raise `ForgeDocumentConflict` (a `ForgeHTTPError` subclass) for a stale document save. Other HTTP 409 errors, including project contention, retain their original type. The SDK sends one PUT and keeps the session. It requests structured conflict details and recognizes the two legacy revision messages.

Keep the original content and your draft. On conflict, call `document(project, path)` again and compare its content with both. Review the merge, then call `save_document(project, path, reviewed_text, latest.data["sha256"])` only after approval. Use `await` for both methods on the async client. A later change may require another review.

The exception's `current_sha256` is an optional observation at conflict time. It can be absent on older servers, after deletion or when read access is restricted. Never substitute it for a fresh read or silently recreate a missing file.

## Membership revisions

For both control-plane clients, read the target member’s `membership_revision` from `members()` and pass it to `update_member(user_id, memberships, active=active, expected_revision=revision)`. The revision covers membership assignments and active status. HTTP 409 raises `ForgeHTTPError`. Fetch the latest member and reconcile changes before submitting another update. Omitting the revision preserves the unconditional request format used by older servers. If the server does not supply a revision, callers that require conflict detection should decline the update.

## Area message history

Both control-plane clients accept `messages(area_id, limit=100, cursor=None, before=None)`. Each page lists up to 200 messages in chronological order. Pass either the previous page’s opaque `next_cursor` or a Python `datetime` for the exclusive initial timestamp bound. Timestamp boundaries can exclude ties. A stale or unavailable cursor raises `ForgeHTTPError` with status 410.

Use `iter_messages(area_id, page_size=100, max_items=10_000)` with `for` or `async for` for newest-first history across pages. It accepts the same initial cursor or timestamp, follows only server cursors, retains one page plus seen IDs, and allows at most 100,000 items. Each nonfinal page must advance. Older servers support individual timestamp pages. Cursor requests and traversal fail with `ForgeHTTPError` when continuation metadata is absent.

## Cluster ownership

Pass `max_attempts=3, total_timeout=5.0` to either cluster constructor or `AsyncForgeCluster.create` to allow up to three SDK attempts in five seconds per request. Both limits default to None. Endpoint retries count against the same cap and backoff consumes elapsed time. Shorter client deadlines still apply. Exhausted attempts give `ForgeClusterUnavailable` on eligible failover, while deadline expiry raises `ForgeDeadlineExceeded`. The same sync and cleanup limits described below apply. Custom client overrides must forward request keyword arguments to the SDK. Extra sends inside a custom transport are outside the attempt count.

Cluster requests now respect the cooldown even when every circuit is open. If no endpoint is eligible, `ForgeClusterUnavailable.reason` is `circuits_open` and no request is sent. After recovery one caller per endpoint per cluster can probe at a time. A probe is one endpoint visit including any configured client retries. Success restores service, a transient failure restarts cooldown, and cancellation or an unrelated error releases the slot without certifying recovery. Explicit health checks remain independent.

Use `ForgeClusterUnavailable.reason` and `.attempts` instead of parsing messages. Each frozen `ClusterAttempt` identifies a failed endpoint visit by zero-based index in the configured endpoint sequence, in actual routing order. It reports timeout, transport or HTTP with status. Client retries within a visit are collapsed. Messages now omit endpoint names, response bodies, request IDs and transport text and show up to 16 visits. Treat raw individual exceptions, tracebacks and request observers separately as sensitive.

Give each endpoint its own client. The factory owns unfinished allocations until it returns a client, then the cluster owns that client. `ForgeCluster(...)` closes previously returned clients on factory failure. For async construction use `async with await AsyncForgeCluster.create(endpoints, client_factory=factory) as cluster:` to await rollback before an error escapes. The existing synchronous `AsyncForgeCluster(...)` constructor cannot await cleanup if a later client fails. Migrate fallible factories to `create`.

Cleanup attempts all acquired clients and preserves the factory error if a close fails. Cancellation during async rollback propagates after cleanup. Custom close methods must finish in bounded time.

## Retry and routing rules

With `RetryPolicy`, only GET, HEAD and OPTIONS retry by default. By default, clusters fail over only these reads. Existing callers relying on PUT, DELETE or keyed writes being replayed must now reconcile uncertain outcomes before resubmitting.

Use integer attempt numbers from 1 to 10, numeric delays from 0 to 60 seconds, a multiplier from 1 to 10 and a jitter ratio from 0 to 1. Booleans and nonfinite values are rejected. The policy takes an immutable snapshot of configured HTTP error statuses (400–599).

For retryable statuses, `Retry-After` accepts seconds or an HTTP date. Past dates give zero delay, future dates and numeric delays are capped by `max_backoff_seconds`, and malformed values fall back to exponential backoff with configured jitter. The optional `RetryPolicy(utc_clock=...)` callable must return a timezone-aware datetime. The default uses UTC. This cap applies per wait.

Set `RetryPolicy(total_timeout=5.0)` to share five monotonic seconds across attempts and backoff. The default is no total limit. HTTPX phase timeouts shrink to the remaining budget. If the next wait would consume that budget, `ForgeDeadlineExceeded` chains the last failure and skips the wait. Async transport waits are cancelled at expiry and cleanup is drained. Sync streams check elapsed time between reads. Blocking transport calls, synchronous processing and cleanup can finish late. A timed-out mutation may have committed. Reconcile before resubmitting.

Cluster failover on HTTP responses is limited to 502, 503 and 504 for eligible reads and explicitly authorized shared-ledger RPCs. Other statuses including 500 and 501 now propagate directly without degrading circuit health. A client can still configure its own same-endpoint retry statuses. A duplicate JSON member detected during decoding always stops both retry and failover, even on a 503.

Eligible requests can retry HTTPX timeouts (including pool waits), connection, read and write failures. A chained SSL error, a protocol or proxy error, a decoding error or an unclassified transport failure stops the request without retry or cluster failover. Custom transports should preserve the underlying exception chain. These rules apply to transport errors independently of the HTTP status policy.

For a POST RPC that you have verified commits all effects and its idempotency record in one SQL transaction, use `client.call_operation("demo", "transfer", payload, idempotency_key=command_id, retry_idempotent_operation=True)` with a retry policy. The async client takes the same arguments. This caller assertion requires the default Idempotency-Key header, a stable principal and one ledger behind the URL. The SDK snapshots the JSON object and reuses the request ID and key on that endpoint. It cannot discover the server configuration or deduplicate external effects. Mutation failover requires a separate shared ledger declaration on the cluster endpoints and the RPC. Multipart and atomic batches remain single attempt.

## Bounded collection traversal and atomic batches

Both clients support `iter_items(..., pagination="offset" | "cursor")`. The default remains offset; use cursor mode only for resources configured with `pagination_mode: cursor`. The first fetch captures filters, including list values and repeated keys in `httpx.QueryParams`. Later changes to the caller’s list do not affect traversal. Passing `params={"cursor": saved_cursor}` resumes a cursor. Cursor mode rejects `offset` and `sort`. Offset mode accepts an explicit non-negative starting offset.

```python
async with AsyncForgeClient(url, api_key=key) as forge:
    async for task in forge.iter_items(
        "task-board", "tasks-feed", pagination="cursor", page_size=50, max_items=500,
        params={"status": "todo"},
    ):
        print(task["title"])
    result = await forge.batch_create_items("task-board", "tasks", [
        {"title": "Plan release"}, {"title": "Review release", "priority": 3},
    ])
```

For page-level recovery use `iter_pages` on either client. It accepts the same traversal options and yields `ForgePage` objects. Commit every row in a page before saving its opaque `checkpoint`. Persist completion separately when the checkpoint is `None`, since passing `None` starts a new traversal. An item cap can stop iteration with a usable checkpoint.

```python
for page in forge.iter_pages("task-board", "tasks", params={"status": "todo"}, checkpoint=saved):
    store_page_and_progress(page.items, page.checkpoint, finished=page.checkpoint is None)
```

Resume with the same base URL, project, resource, mode, filters and ordering. Omit the starting offset or cursor. Budgets reset on resume. A mismatch raises `ValueError` before any request. The checkpoint contains the position and a checksum for accidental mismatches. Keep it private in trusted storage and use the same account. It grants no permissions and provides no snapshot or exactly-once guarantee.

Offset pages may omit `offset`, `total` and `has_more`. When present, the echoed offset must match the requested integer. A nonnegative integer total must account for the returned rows, and a boolean `has_more` must agree with that total. An empty page at or beyond the total is valid. The SDK uses either continuation hint to follow short pages or stop on a full final page. Without hints it uses the effective page limit. Inconsistent metadata or an empty page claiming more rows now raises `ForgeHTTPError` before yielding that page. Totals describe each response and can change between requests.

Both iterators accept optional `max_pages` (1–1,000,000 logical page fetches) and `traversal_timeout` (positive finite seconds from first iteration). Omitting both preserves existing behavior. The monotonic clock includes consumer pauses. Checks run before each fetch and before accepting its response. A late page yields no rows. Already accepted pages finish yielding. In-flight HTTP calls and retries still use the client timeout and retry policy.

Catch `ForgePaginationLimit` and inspect `reason` for the exhausted budget. To resume, keep the same filters and pagination mode, replacing the original offset or cursor with `exc.resume_params`. An empty mapping means restart from the first page. Keep cursors private. Resuming starts fresh budgets and does not guarantee a consistent snapshot.

Iteration fetches on demand, buffers at most one bounded response and stops at `max_items`. Stopping or cancelling async iteration does not start a new page. Invalid pages and repeated cursors raise `ForgeHTTPError` with the server request ID. A cursor is not a database snapshot; changes to its ordering field during traversal can change results.

`batch_create_items` sends one transaction to the resource's `/_batch` endpoint. It requires 1–5000 object payloads; the configured server `max_batch_size` may be lower. The entire batch succeeds or rolls back. The server batch endpoint does not implement idempotent replay, so the helper never automatically retries or splits it. If a network failure leaves the result uncertain, reconcile application identifiers before resubmitting.

Collection iterators and cluster bulk helpers are bounded. The default bulk input ceiling is 10,000 items; raise it only after evaluating memory and downstream capacity. Both helpers validate the input count before dispatch and retain inputs and ordered results in memory. Sync creation submits at most `max_workers` worker futures. Async bulk keeps at most `concurrency` item tasks in flight and checks completed tasks for cancellation before admitting more. On interruption, already running sync work can finish and is joined. Neither helper reverses completed writes.

Multipart file uploads are never retried or failed over automatically, even with an idempotency key. Retry explicitly with a fresh body after checking the upload outcome. Cancelling async bulk work, including cancellation raised by an individual operation, cancels and waits for its sibling operations before returning. Completed server-side effects cannot be rolled back by cancellation.

## Control-plane security

- Remote HTTP is rejected; `allow_insecure_http=True` is restricted to loopback development endpoints.
- Embedded URL credentials, cross-host absolute paths, traversal, backslashes, fragments and control characters are rejected.
- Redirect following, ambient proxy variables and cookie persistence are disabled.
- Session, invitation and call credentials must match the server's exact v0.5.2 token formats.
- Login/setup credentials are not reused as application API keys.
- Adopted access tokens are removed from returned payloads and cleared on logout, close or HTTP 401.
- Response and attachment sizes are bounded.
- Uploads open regular non-symlink files with no-follow protection where supported, verify file identity and upload a bounded snapshot.
- Both control-plane clients expose `stream_attachment(attachment_id, expected_sha256=..., expected_size=...)` with the same iterator contract as `stream_bytes` and the attachment byte budget. Only a complete HTTP 200 response is accepted.
- For a file, `download_attachment(attachment_id, path, expected_sha256=..., expected_size=...)` streams into a private staging file. Both expectations are optional. Use the `sha256` and `size` from the same trusted attachment record returned by `attachments(area_id)` for the selected ID. Neither field authenticates the source. A non-negative integer size is checked even without a Content-Length header. A length or digest mismatch raises `ForgeIntegrityError`. An expectation above the configured byte limit raises `ForgeResponseTooLarge` before the request. An incomplete body, digest mismatch or cancelled transfer discards the partial file before publication. Cancellation during final publication waits for the worker. If the complete file became visible, directly awaiting the operation raises `ForgeAttachmentCommittedOnCancel`, an `asyncio.CancelledError` subclass with `committed=True` and the resolved `destination`. If directory sync or cleanup failed after publication, its cause is `ForgeAttachmentDurabilityError`. When awaiting a task, catch `asyncio.CancelledError as exc` and call `ForgeAttachmentCommittedOnCancel.from_cancellation(exc)` before re-raising. Python 3.10 can wrap the original cancellation in a plain cancellation. The helper checks both forms. A result of `None` means the exception carries no publication record. Other wrappers may discard that information. Inspect the destination before retrying.
- Use `download_attachment(attachment_id, path, overwrite=False)` to preserve an existing destination. A file or symlink already there raises `FileExistsError`, including one created while the request was pending. Windows uses a non-replacing rename. POSIX uses a hard link and fails if the filesystem cannot create one. For compatibility the default remains `overwrite=True`, which replaces the selected name atomically. Both modes reject an existing directory.
- Downloads resolve the selected parent and capture its filesystem identity before the request. A detected parent change aborts publication. On supported POSIX systems the SDK creates, replaces and removes the temporary file relative to the verified directory descriptor and syncs the directory after replacement. A final symlink is replaced without modifying its target.
- A file sync failure before publication leaves any original file in place. If the directory sync or close fails after publication, `ForgeAttachmentDurabilityError` (also an `OSError`) reports `committed=True` and the resolved `destination`. The new file is visible but may not survive a crash. Inspect its contents and resolve the filesystem error before retrying. A blind retry can overwrite a newer file.
- Use a private directory with trusted ancestors. On systems without directory descriptors, including Windows, path rechecks cannot prevent a simultaneous rename or junction swap. If that check fails, the SDK avoids deleting through a changed path. A temporary file may remain in the original directory. The SDK cannot protect a directory whose contents are writable by another user.
- Call tickets travel to the local browser client in the URL fragment; the browser presents the ticket to the same-origin call API; v0.5.2 call-client revision 2 uses HTTP signaling.

These controls reduce common client-side mistakes; they do not replace server authorization, TLS validation, secret storage or endpoint hardening.

## Optional YoungLion/DDM adapters

Both extras install YoungLion 0.1.x. The SDK imports it on demand.

DDM and YoungLion request bodies require unique string keys at every level. Convert non-string keys explicitly and check for collisions before sending. Values may be JSON scalars, mappings, lists, tuples or trusted adapters implementing `to_dict()`. Cycles, nonfinite numbers and unsupported types raise `ForgeIntegrationError` before dispatch. Reusing an acyclic object in different branches is allowed.

Conversion allows 64 nested steps, 100,000 visits including containers and adapter results, and 8 MiB of UTF-8 text across names and string values. These limits cover the SDK traversal. They cannot bound work performed internally by custom adapters or predict the exact encoded HTTP body size.

Sync and async adapters return `DDMResponse`, a `ForgeResponse` subclass. Existing `response.data.to_dict()` calls keep the `{"value": ...}` wrapper for non-object responses. Use `response.to_json_value()` to recover the JSON root, including an actual object with a single `value` key. The separate `root_kind` field identifies object, array, string, boolean, number or null. An empty HTTP body follows the base client’s `None` convention. Standalone `as_ddm()` has no response metadata.

Install either extra:

```bash
python -m pip install "json-api-forge-client[younglion]"
python -m pip install "json-api-forge-client[ddm]"
```

```python
from YoungLion import DDM
from json_api_forge.integrations import YoungLionForgeClient

with YoungLionForgeClient.connect("https://forge.example.com", api_key="...") as forge:
    result = forge.create_item("accounts", "profiles", DDM({"name": "Ada"}))
    print(result.data.to_dict())
```

Both YoungLion clients support `create_item`, `list_items`, `get_item`, `update_item`, `delete_item` and `call_operation`. Updates default to PATCH. Pass `replace=True` for PUT. The context manager closes the underlying client, including a client supplied to the constructor. The asynchronous facade awaits network I/O and propagates cancellation. Local DDM conversion and custom `to_dict()` implementations run inline.

```python
from json_api_forge.integrations import AsyncYoungLionForgeClient

async with AsyncYoungLionForgeClient.connect("https://forge.example.com") as forge:
    result = await forge.list_items("accounts", "profiles", params={"limit": 10})
    profiles = result.to_json_value()
```

## HTTPX compatibility checks

The distribution job requires two clean installations of the SDK. One pins
HTTPX 0.28.0. The other lets pip resolve the newest stable version allowed
by the SDK metadata. Each job logs the installed version and import path,
then runs the SDK suite outside the source tree. The loopback HTTP tests
hold a response open to check pool contention, cancellation and reuse.

## Release artifacts

The GitHub Action performs:

1. SDK-only branch ownership and manifest checks.
2. Ruff, compilation and Python 3.10–3.14 unit matrices on Linux, Windows and macOS x64/ARM64.
3. Clean PEP 517 installs across six Linux families, including musl and Rocky Linux 9/cPanel-family.
4. A real server/SDK contract test against `main`.
5. Branch-aware coverage gates.
6. Two wheel builds compared byte-for-byte and two sdist payloads compared structurally.
7. Wheel content, metadata, typing marker and out-of-tree installation checks.
8. A checksummed artifact bundle suitable for manual PyPI and GitHub Release publication.

The workflow deliberately has `contents: read` and never publishes a package or creates a release.

### Failover for transactional RPCs

Only declare a shared domain after verifying that the endpoints use the **same transactional idempotency store**, project, principal and operation semantics. A matching label is an operator assertion. The SDK cannot verify database topology. Independent stores with the same label can execute a command twice.

```python
from json_api_forge import ForgeCluster, ForgeEndpoint

endpoints = [
    ForgeEndpoint("east", "https://east.example.org", shared_idempotency_domain="orders"),
    ForgeEndpoint("west", "https://west.example.org", shared_idempotency_domain="orders"),
]
with ForgeCluster(endpoints, max_attempts=2, total_timeout=5) as cluster:
    result = cluster.call_operation(
        "demo", "transfer", payload, idempotency_key=command_id,
        retry_idempotent_operation=True, shared_idempotency_domain="orders",
    )
```

The async cluster accepts the same arguments. Use a stable command ID and credentials for the same principal on both endpoints. With an explicit domain, only matching endpoints are eligible, including the first attempt. Without the domain, retry eligibility on one endpoint does not authorize mutation failover. Keep the domain unset for operations with external side effects or independent databases.
