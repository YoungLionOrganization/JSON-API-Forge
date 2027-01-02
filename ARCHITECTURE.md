# JSON API Forge — Python SDK architecture

Audit revision: `1351380a6bbcb9a7ddbdc7873b99e89f0e03d939` (2026-12-14 Asia/Baku). [SDK build #22](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/47792283279) failed overall; Apple Silicon Python 3.14 job cancelled and reproducible package job skipped; ownership/coverage/contract and other shown jobs succeeded. [CodeQL #165](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/47792283193) succeeded. python-library-v0.5.2 prerelease published 2026-11-14; no new release authority.

## Shared preamble

Living engineering contract for `python-library`. Read [AGENTS.md](AGENTS.md), this preamble and only selected numbered leaf, parent, dependencies and source/tests. [PYTHON_LIBRARY.md](PYTHON_LIBRARY.md) owns public SDK contract. Root [ROADMAP.md](ROADMAP.md) is execution ledger. Server runtime, Qt Editor and examples remain separate products.

### System boundary

- `json-api-forge-client`, import `json_api_forge`, pure Python, >=3.10, declared 3.10–3.14 matrix, HTTPX >=0.28,<1.0. Sync/async application clients, enterprise cluster and separate Editor control-plane clients.
- URL/path/credential/budget validation → owned HTTPX transport → bounded response decoder → typed ForgeResponse/errors/observer. Strict JSON and lifetime/cancellation semantics; no unsafe automatic mutation replay. Server owns actual authorization, transactions and idempotency.
- Offset/cursor iteration lazy; atomic server batch distinct from independently scheduled bulk. Cluster routing/circuit breaker is not shared data or idempotency guarantee. Attachments are bounded explicit local I/O with atomic publish, no automatic upload replay.
- Optional YoungLion/DDM lazy adapters, not required for base SDK. DDM conversion must preserve supported JSON types and explicit metadata; do not claim full binary DDM wire support. No server, GUI, mandatory cloud, telemetry or automatic publishing.

```mermaid
flowchart TD
  APP[Caller / optional DDM facade] --> API[ForgeClient / AsyncForgeClient]
  APP --> CLUSTER[Cluster / routing / breaker / bulk]
  CLUSTER --> API
  ADMIN[EditorControlPlaneClient / Async variant] --> API
  API --> POLICY[URL / credential / deadline / replay / budgets]
  POLICY --> HTTP[Owned HTTPX transport]
  HTTP --> SERVER[main / canonical wire contract]
  HTTP --> DEC[Bounded JSON / typed errors / response]
  DEC --> APP
  ADMIN --> IO[Owned attachment I/O / atomic destination]
  DEC --> OBS[Redacted observer / attempt metadata]
```

### Evidence and execution policy

- P0 protocol, data integrity, credentials, replay, cancellation and release; P1 advanced UX/observability/integrations/performance; P2 future scope, governance always P0. All 50 SDK issues individually mapped. Reports may predate newer implementations; reproduce first.
- Order: 1–7 and 25 safety; 8–11 wire/data; 12–15 cluster; 16–21 management/files; 22–24 optional/scale; 26/27/28 packaging and tests; 29 governance throughout. Critical issue priority overrides group order.
- Record exact SHA, fixture/command/environment, expected/actual and gaps; mock HTTP, real main contract, OS matrix, installed wheel and reproducible release are distinct. Preserve sync/async parity, compatibility and no secret logs.
- Preserve actual SASH 1.1 terms and third-party obligations, CLA, material AI disclosure, human review. No version/tag, release/PyPI upload, branch merge or production mutation; update MANIFEST.sha256 for every change.

Primary references: [SDK contract](PYTHON_LIBRARY.md), [package metadata](pyproject.toml), [public exports](json_api_forge/__init__.py), [release checklist](RELEASE_CHECKLIST.md), [security](SECURITY.md), [AI policy](AI_USAGE_POLICY.md), [canonical server API](https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/docs/32-API-Semantics-and-HTTP-Contracts.md), [control plane](https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/docs/42-Editor-Control-Plane.md).


## 1.0 Package boundary public API and ownership

**Priority:** P0. **Ownership / inspect:** pyproject.toml; json_api_forge/__init__.py; json_api_forge/_version.py; PYTHON_LIBRARY.md.

**Contract:** Independent typed SDK package and export surface; no runtime/server/editor copy or import-time optional dependency, stable versioned compatibility.

**Dependencies:** None; all groups.

### 1.1 Preserve independent distribution

**Implementation / acceptance:** json-api-forge-client package, json_api_forge import, Python 3.10–3.14 declared lanes and py3-none-any wheel; no server/editor/examples sources or mandatory framework.

### 1.2 Maintain public exports

**Implementation / acceptance:** ForgeClient/AsyncForgeClient, clusters, control-plane clients, options/models/errors and integration facade names stable; explicit __all__ and typed imports.

### 1.3 Define SemVer and deprecation policy

**Implementation / acceptance:** Additive changes preserve signatures and response fields; breaking changes documented with migration, owner-approved version and package release.

### 1.4 Keep optional integrations lazy

**Implementation / acceptance:** Base import depends only on supported HTTPX; YoungLion/DDM extras optional and imported when needed; no network or filesystem side effects at import.

### 1.5 Preserve generic response type

**Implementation / acceptance:** ForgeResponse[T] metadata independent of payload; distinguish JSON object/array/scalar/null and no body, do not coerce root type silently.

### 1.6 Document source baseline

**Implementation / acceptance:** pyproject.toml declares 0.5.2, Python >=3.10, HTTPX >=0.28,<1.0; actual compatibility requires matrix.

### 1.7 Record independent package identity

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** pyproject.toml declares json-api-forge-client 0.5.2, Python >=3.10 and HTTPX >=0.28,<1.0.

## 2.0 Client lifecycle transport ownership and sync/async parity

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/_io.py; tests/test_async_transport_cleanup.py; tests/test_python_library.py.

**Contract:** Each sync/async client owns defined transport and stream lifetimes; explicit close/cancel semantics and parity, no hidden orphan resources.

**Dependencies:** 1; feeds 3–7, 12–21.

### 2.1 Define client-owned transport

**Implementation / acceptance:** Client constructs and closes owned HTTPX transport exactly once; injected transport ownership explicit, context manager and close idempotent.

### 2.2 Qualify synchronous context manager

**Implementation / acceptance:** Success/error/partial init and repeated close, no leaked sockets or reuse after close; document supported thread use.

### 2.3 Qualify asynchronous context manager

**Implementation / acceptance:** Cancellation-safe __aexit__/aclose, no event-loop blocking, close stream/client and re-raise cancellation.

### 2.4 Preserve async stream ownership

**Implementation / acceptance:** _OwnedResponseStream and _stream_async close on response decode error, cancellation or early consumer stop; no leaked pool lease.

### 2.5 Keep sync/async public parity

**Implementation / acceptance:** Same defaults, validation, wire semantics and typed errors; async-specific await/cancellation documented, no silent feature gap.

### 2.6 Bound client and response lifetimes

**Implementation / acceptance:** No global shared client across unrelated origins or credentials; reset owned resources on close, no hidden background worker.

## 3.0 URL path origin and request construction

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/control_plane.py; tests/test_v051_security.py.

**Contract:** URL and path construction enforce configured origin and segment identity; custom request cannot bypass credential or traversal rules.

**Dependencies:** 1, 2; feeds 4–9, 16–21.

### 3.1 Validate canonical base URL

**Implementation / acceptance:** HTTPS default; explicit HTTP only supported loopback, reject embedded credentials, fragments, control chars and malformed authority.

### 3.2 Encode project/resource/item paths

**Implementation / acceptance:** Segment-aware percent encoding, relative path only, reject traversal/backslash/absolute authority and ambiguous encoded separators.

### 3.3 Preserve resource route structure

**Implementation / acceptance:** Document _route versus _segment: allowed nested resource path and opaque item ID, no user input as host or scheme.

### 3.4 Validate query params and headers

**Implementation / acceptance:** Bound supported types, protect reserved headers and reject control chars; preserve explicit filters and avoid secret query serialization.

### 3.5 Disable unsafe redirects and ambient state

**Implementation / acceptance:** No auto redirect, proxy environment or persistent cookies by default; never forward credentials across origins.

### 3.6 Qualify general request interface

**Implementation / acceptance:** Method/path/content expectations and request ID, auth/size/timeout enforced equally with convenience methods; no bypass by custom headers.

## 4.0 Credentials TLS proxy and connection policy

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/control_plane.py; json_api_forge/options.py; tests/test_v051_security.py.

**Contract:** Credentials, TLS, proxy and pool policy are typed and origin-bound; no trust downgrade, ambient credential leak or unlimited connections.

**Dependencies:** 2, 3; feeds 7, 12–16.

### 4.1 Separate credential types

**Implementation / acceptance:** API key and control-plane bearer/setup/invitation/ticket have distinct validated formats and contexts, no mixing or implicit reuse.

### 4.2 Protect authorization headers

**Implementation / acceptance:** Reject header injection, credential ambiguity and unsafe override; use scoped header construction and no token in repr/logs.

### 4.3 Keep TLS verification on

**Implementation / acceptance:** Use platform trust by default, approved private CA/mTLS as explicit typed option, no verify=False production fallback.

### 4.4 Document HTTPX configuration surface

**Implementation / acceptance:** Timeout phases, pool/connection limits, proxy/TLS, custom transport and ownership; consistent sync/async behavior.

### 4.5 Qualify explicit private endpoint policy

**Implementation / acceptance:** Control-plane allow_insecure_http limited to loopback, normal client same policy where applicable, no implicit environment override.

### 4.6 Test transport failure without network exposure

**Implementation / acceptance:** Synthetic TLS/proxy/mock transport fixtures and isolated local server; no real credential or production request.

### 4.7 Add configurable HTTP connection pool limits

**Implementation / acceptance:** Expose validated max connections, keepalive and pool timeout through a shared transport options object.

**Reported issue:** [#106](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/106) — [Python SDK][P2] Add configurable HTTP connection pool limits. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

SDK construction fixes HTTPX defaults and exposes no first-class pool sizing for constrained or high-concurrency workloads.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L326-L336

**Required verification:**

- Use a local server with concurrent calls and assert configured connection and wait limits.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_connection_pool.py` passed in a 160-test selection. With `TransportOptions` in `json_api_forge/options.py` and `client.py`, a held loopback request excluded a second request from the only connection. Both clients raised pool timeouts. The sync client reused a connection and async cancellation released its slot. Custom transports manage their own pool. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311).

### 4.8 Support explicit private CA and mutual TLS configuration

**Implementation / acceptance:** Expose safe SSL context or verified CA and client certificate configuration; reject insecure defaults and document examples.

**Reported issue:** [#107](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/107) — [Python SDK][P1] Support explicit private CA and mutual TLS configuration. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Private Forge deployments need trusted custom CA and optional client certificate support without disabling TLS.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L326-L336

**Required verification:**

- Use a private CA test server and mTLS server; verify correct trust succeeds and wrong trust fails.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_private_tls.py` passed in a 145-test selection. With `TransportOptions` in `json_api_forge/options.py` and `client.py`, sync and async loopback handshakes succeeded with a private CA and trusted client certificate. Unrelated roots, missing or foreign client identity under mTLS and plain HTTP with TLS files failed. Raw TLS alerts were not retried. The PEM file interface does not prompt for encrypted keys. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

### 4.9 Provide opt-in controlled proxy support

**Implementation / acceptance:** Add explicit proxy settings with secret-safe diagnostics, no ambient proxy inheritance and documented credential handling.

**Reported issue:** [#108](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/108) — [Python SDK][P2] Provide opt-in controlled proxy support. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

trust_env=False is a sound default, but managed networks require explicit, safely configured proxy routing.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L326-L336

**Required verification:**

- Verify direct default, explicit proxy and rejected malformed proxy settings without leaking credentials.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 4.10 Make request credential policy explicit and typed

**Implementation / acceptance:** Offer typed mutually exclusive authentication modes or explicit supported combinations; document reserved headers and avoid silent overrides.

**Reported issue:** [#109](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/109) — [Python SDK][P1] Make request credential policy explicit and typed. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Extra headers may carry authentication and cookie-like fields; SDK should establish an intentional, deterministic policy for API keys and bearer authentication.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L115-L152

**Required verification:**

- Test case-insensitive duplicate credential headers, invalid combinations and bearer/API-key requests.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_request_credentials.py` passed in a 145-test selection. The sync and async HTTPX fixtures for `json_api_forge/client.py` and `enterprise.py` rejected mixed, duplicate and cookie credentials before I/O. Cluster calls sent only the selected endpoint credential and endpoint repr omitted secrets. A single Bearer header remains available on otherwise anonymous requests. Custom factories own credential selection. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

## 5.0 Request bodies JSON fidelity and outbound budgets

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/models.py; tests/test_response_json.py.

**Contract:** Request representation distinguishes omitted/null and raw/multipart/JSON, validates type and byte budgets before I/O.

**Dependencies:** 2–4; feeds 7, 9–11, 20, 22.

### 5.1 Separate omitted body from JSON null

**Implementation / acceptance:** Use sentinel or equivalent typed state, preserve explicit null vs absent Content-Length/Content-Type semantics in both clients. **Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_json_body.py` passed in a 160-test selection. The sync and async HTTPX mock handlers saw no JSON content type and zero body bytes for omitted POST bodies. Explicit None sent four bytes with the JSON media type. Control-plane reads set neither entity header. See `json_api_forge/client.py` and `control_plane.py`. This checks assembled requests before network delivery. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311).

### 5.2 Validate finite JSON payloads

**Implementation / acceptance:** Reject NaN/Infinity, unsupported custom objects and ambiguous mapping keys; preserve integer/bool/float/string/array/object semantics.

### 5.3 Bound serialization before sending

**Implementation / acceptance:** Hard byte ceiling and nested depth/items, fail before network where possible, no hidden unbounded intermediate serialization.

### 5.4 Separate JSON multipart and raw body

**Implementation / acceptance:** Exactly one supported body kind, explicit content headers and non-replayable stream behavior; no automatic resend of consumed file.

### 5.5 Preserve header and request ID identity

**Implementation / acceptance:** Validate ID syntax/length; same ID across allowed attempts, idempotency key independent and not logged as credential.

### 5.6 Qualify custom request extension

**Implementation / acceptance:** Document limits, typed options and unsupported cases; convenience CRUD/RPC uses same validation and budget.

### 5.7 Distinguish intentional JSON null from omitted request body

**Implementation / acceptance:** Use an internal sentinel and explicit encoding for JSON null while preserving backwards compatibility for omitted arguments.

**Reported issue:** [#110](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/110) — [Python SDK][P2] Distinguish intentional JSON null from omitted request body. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

json_body defaults to None, which cannot distinguish a JSON null payload from an absent request body.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L338-L369

**Required verification:**

- Verify wire bodies for omitted, null, empty object, false and zero in both clients.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_json_body.py` passed in a 160-test selection. Both clients in `json_api_forge/client.py` sent distinct HTTPX mock request bodies for omission, null, {}, false and zero. Explicit null with multipart failed before dispatch. Wrappers that previously forwarded None for no body must omit the argument as described in `PYTHON_LIBRARY.md`. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311).

### 5.8 Enforce outbound request body byte budgets

**Implementation / acceptance:** Add configurable JSON and multipart byte budgets, fail before network submission where possible and document stream limitations.

**Reported issue:** [#111](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/111) — [Python SDK][P2] Enforce outbound request body byte budgets. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Response memory is bounded, but large user-generated JSON or multipart input needs a corresponding outbound budget.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L338-L369

**Required verification:**

- Submit oversized JSON and files; assert early bounded failure and zero network writes.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 6.0 Response decoding protocol errors and bounds

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/errors.py; json_api_forge/models.py; tests/test_response_json.py; tests/test_python_library.py.

**Contract:** Response decoding is bounded strict JSON with root fidelity, metadata and typed protocol/HTTP errors; close owned stream on every path.

**Dependencies:** 2–5; feeds 7–11, 16–23.

### 6.1 Validate response body budget

**Implementation / acceptance:** Stream and count before full allocation, reject invalid Content-Length/encoding and response exceeding configured ceiling, close stream on error.

### 6.2 Preserve strict duplicate JSON rejection

**Implementation / acceptance:** ForgeDuplicateJSONMemberError public export, test nested duplicate names, malformed/nonfinite JSON and valid root types; avoid reintroducing #112 fixed behavior.

### 6.3 Decode status and body semantics

**Implementation / acceptance:** JSON content type and allowed empty body/204/HEAD, distinct protocol vs transport vs HTTP error; do not interpret arbitrary HTML as successful JSON.

### 6.4 Preserve response metadata

**Implementation / acceptance:** Status/request ID/cache status/replay marker with data, validate header values and case, no loss through wrappers.

### 6.5 Bound error response parsing

**Implementation / acceptance:** Apply same byte/decode constraints and safe error taxonomy on non-2xx, retain structured detail only as explicitly exposed and not auto-logged.

### 6.6 Qualify sync/async response cleanup

**Implementation / acceptance:** Oversize, duplicate keys, malformed JSON, missing type and cancellation close exactly once; subsequent request still works.

### 6.7 Validate exact response-budget parameter types and ceilings

**Implementation / acceptance:** Centralize strict integer validation, reject booleans/fractions, establish configurable hard ceiling and apply per-request overrides consistently.

**Reported issue:** [#105](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/105) — [Python SDK][P2] Validate exact response-budget parameter types and ceilings. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

PR #209 replaced integer coercion with exact byte counts. The constructor ceiling covers both the client default and request overrides. Control-plane file transfers retain their separate allowance.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/6a631a807d511d54f695338e5773948779e84714/json_api_forge/client.py#L281-L292

**Required verification:**

- Test invalid types, boundary values and attempts to exceed the client hard ceiling.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** On Linux CPython 3.12.14, 26 of 30 budget cases failed against dcd313f. On 6a631a807d511d54f695338e5773948779e84714, `python -m pytest -q tests/test_response_budget.py tests/test_python_control_plane.py tests/test_session_adoption.py` passed 92 tests. MockTransport recorded no requests for invalid overrides, accepted exactly 2048 bytes and rejected oversized responses. Both control clients downloaded a small fixture with a 512 MiB allowance. This verifies the configured limit without allocating a 512 MiB payload. [SDK CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53178794555) passed, including the platform matrix, server contract and installed distributions.

### 6.8 Validate response content type and empty-body semantics

**Implementation / acceptance:** Validate content-type/status combinations with a documented compatibility option for legacy servers.

**Reported issue:** [#113](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/113) — [Python SDK][P2] Validate response content type and empty-body semantics. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

JSON decoding does not enforce media type and an empty success body maps to None; callers need an explicit contract for 204 versus malformed 200.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L165-L205

**Required verification:**

- Test JSON media types, HTML mislabeled as success, 204 and empty 200 responses.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 6.9 Introduce a dedicated protocol error taxonomy

**Implementation / acceptance:** Add a backward-compatible ForgeProtocolError and distinguish decode/shape errors from HTTP status errors.

**Reported issue:** [#114](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/114) — [Python SDK][P2] Introduce a dedicated protocol error taxonomy. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Malformed successful responses are represented as ForgeHTTPError with a success status, complicating programmatic error handling.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/errors.py#L24-L58

**Required verification:**

- Assert exception classes for malformed 200, invalid schema, 401, 503 and transport failures.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 6.10 Record duplicate JSON error export

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** json_api_forge/__init__.py exports ForgeDuplicateJSONMemberError; tests remain independently qualified.

## 7.0 Retry deadlines and safe mutation replay

**Priority:** P0. **Ownership / inspect:** json_api_forge/options.py; json_api_forge/client.py; json_api_forge/enterprise.py; tests/test_python_library.py.

**Contract:** End-to-end retry policy conservatively distinguishes safe reads and explicit mutation replay contracts, with total deadline and stable request identity.

**Dependencies:** 2–6; feeds 14–16, 20.

### 7.1 Preserve bounded retry options

**Implementation / acceptance:** RetryPolicy max_attempts 1–10, finite backoff 0–60s and bounded jitter/status codes, validate bool/fraction/extreme values.

**Verification evidence:** 7f6e6e8377b1b98c0b8315f5bd219b20010ded64 plus options.py. Linux x86_64, CPython 3.13.5. Fifteen timing option cases initially failed. `pytest -q --cov=json_api_forge --cov-report=json` passed 341, skipped 4. tests/test_retry_timing.py verifies rejection of bool, fractional attempts, extreme integers and nonfinite delays, immutable statuses and capped positive jitter. Policy validation does not enforce an end-to-end deadline.

### 7.2 Define end-to-end deadline

**Implementation / acceptance:** Monotonic deadline across attempts, pool wait, response read and backoff; propagate remaining time, async cancel interrupts wait.

### 7.3 Classify safe read replay

**Implementation / acceptance:** GET/HEAD/OPTIONS only where contract safe; transient statuses and failures eligible, permanent TLS/invalid protocol errors fail closed.

### 7.4 Do not assume method implies safe mutation

**Implementation / acceptance:** PUT/DELETE may invoke declarative side effects; explicit server idempotency capability and caller intent required, no key-only guarantee.

**Verification evidence:**

- Revision: 54fb19ed99f52a04bf66a608e3d317dafaaf88ac plus this change to client.py, options.py and enterprise.py (also 7.11, 14.1).
- Environment and fixture: Linux x86_64, CPython 3.13.5, HTTPX MockTransport, tests/test_mutation_replay.py.
- Command: `pytest -q --cov=json_api_forge`. Expected one default write after a lost response, repeated keyed RPC only on explicit opt-in to the same endpoint.
- Observed: 272 passed, 4 skipped, 91.88% coverage. Sync and async calls retained payload and request identity across permitted attempts. No second ledger contacted.
- Remaining limitations: mocked ledger, caller verifies server configuration. SDK platform CI and real SQL replay qualification pending.

### 7.5 Treat multipart as non-replayable

**Implementation / acceptance:** Never retry/fail over automatic file upload or one-shot body even with key, check actual outcome and reopen explicit fresh source.

### 7.6 Keep same request identity per retry

**Implementation / acceptance:** Request ID and eligible key stable, no mutation if deadline expires; distinguish committed/lost-response uncertainty from known failure.

### 7.7 Test retries with controlled clock

**Implementation / acceptance:** Deterministic backoff, numeric/date Retry-After, cancellation and attempt cap; no real sleep-heavy flaky tests.

**Verification evidence:** See 7.8 for the controlled UTC clock, mocked sleep, revision and cancellation result. The attempt ceiling was also exercised by tests/test_mutation_replay.py in the 7.1 full-suite run.

### 7.8 Honor HTTP-date Retry-After values

**Implementation / acceptance:** Parse RFC-compatible HTTP dates using an injectable UTC clock, apply documented bounds, and preserve numeric behavior.

**Reported issue:** [#90](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/90) — [Python SDK][P2] Honor HTTP-date Retry-After values. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

RetryPolicy.delay only parses numeric values. HTTP-date responses therefore fall back to exponential backoff instead of the server's requested delay.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/options.py#L40-L50

**Required verification:**

- Test future, past, malformed and timezone-bearing dates with a deterministic clock.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** 7.7 and partial 7.8 at 8b93670c6ca23bcbcf6f0a2b3268f70cd081f1c6 plus options.py. Linux x86_64 CPython 3.13.5 HTTPX 0.29.0. Before this change a distant HTTP date used the one-second fallback instead of the five-second cap. `pytest -q tests/test_retry_timing.py` passed 15 fixed-clock and mock transport tests for date formats, bounds, fallback, sync/async request identity and cancellation before redispatch. Full SDK coverage run passed 310, skipped 4. Total request deadlines and CI remain pending.

### 7.9 Enforce an end-to-end retry deadline

**Implementation / acceptance:** Expose a total monotonic deadline shared by attempts and backoff for both sync and async clients.

**Reported issue:** [#91](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/91) — [Python SDK][P2] Enforce an end-to-end retry deadline. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Per-attempt timeout and retry sleep can accumulate into an unexpectedly long operation, especially under an outage.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L338-L441

**Required verification:**

- With several slow retries, verify the operation stops within the configured budget and retains the last diagnostic.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** Partial for 7.2 and 7.9 at 560ec23e92ca9e7b5d13524e34401aaca471c48c plus client.py, options.py and _deadline.py. Linux x86_64, HTTPX 0.29.0. `pytest -q tests/test_request_deadline.py` initially failed 14 cases, then passed all on Python 3.10–3.14. A simulated five-second budget clipped phase timeouts to four and 2.5 seconds, retained the final HTTP or transport diagnostic and denied a third attempt. Slow sync and blocked async streams closed. CPython 3.13 coverage run passed 432, skipped 4. Blocking sync calls and cleanup can outlast the deadline. Hosted CI pending.

### 7.10 Distinguish permanent transport failures from retryable ones

**Implementation / acceptance:** Classify HTTPX failure causes conservatively; never weaken certificate validation.

**Reported issue:** [#92](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/92) — [Python SDK][P2] Distinguish permanent transport failures from retryable ones. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

The HTTPError catch retries broad transport failures; certificate and invalid-protocol failures should not be treated identically to transient connectivity errors.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L338-L441

**Required verification:**

- Inject certificate, connection-reset, pool-timeout and protocol failures and check the documented attempt count.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** Partial for 7.3 and 7.10 at 2412de70a13603e03f93625bfc03f6f4886c1c95 plus client.py and enterprise.py. Linux x86_64, CPython 3.13.5, HTTPX 0.29.0. Fourteen permanent-error cases failed before the fix. With `pytest -q --cov=json_api_forge --cov-report=json` 292 passed and 4 skipped (92.16%). In tests/test_transport_retry.py injected TLS and protocol failures stopped after one attempt, while resets and pool timeouts permitted two attempts then read failover. MockTransport does not qualify a real TLS deployment. CI pending.

### 7.11 Require explicit mutation replay contract

**Implementation / acceptance:** Document and expose explicit mutation replay eligibility, preserving safe read retries and providing a migration path.

**Reported issue:** [#93](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/93) — [Python SDK][P1] Require explicit mutation replay contract. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

The retry policy assumes PUT and DELETE are replay-safe and any keyed request is protected. Declarative operations may have side effects or lack server-side deduplication.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/options.py#L37-L38

**Required verification:**

- Simulate committed mutation followed by lost response and ensure no replay unless the configured contract allows it.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_mutation_replay.py` passed in a 160-test selection. After simulated commit and response loss, the default writes stopped at one attempt. Explicit transactional RPC retries preserved request ID, key and body and produced one ledger entry. See `json_api_forge/options.py`, `client.py` and the migration rules in `PYTHON_LIBRARY.md`. Mock ledger results cannot establish deployment deduplication. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311).

### 7.12 Record current retry policy defaults

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** json_api_forge/options.py declares max_attempts=3 and finite capped backoff; mutation replay requires an explicit keyed RPC contract.

## 8.0 Request observers diagnostics and typed headers

**Priority:** P1. **Ownership / inspect:** json_api_forge/models.py; json_api_forge/errors.py; json_api_forge/client.py; tests/test_python_library.py.

**Contract:** Observers and headers expose redacted structured metadata, not resource secrets or arbitrary unbounded representations.

**Dependencies:** 3–7; applies to 12–16.

### 8.1 Preserve structured RequestAttempt

**Implementation / acceptance:** Method, route/path, attempt, elapsed, status, request ID and safe error fields; no credentials/body/resource ID leak by default.

### 8.2 Separate observer path template and actual resource

**Implementation / acceptance:** Low-cardinality route templates, redact IDs/query/token, opt-in details only with clear privacy boundary.

### 8.3 Bound diagnostic serialization

**Implementation / acceptance:** Depth/item/string/byte budgets, sanitize control chars and redact before truncation, avoid expensive arbitrary repr.

### 8.4 Define observer failure policy

**Implementation / acceptance:** User callback errors cannot change HTTP outcome or leak sensitive data; bounded delivery, sync/async ownership and cancellation.

### 8.5 Expose response headers as typed metadata

**Implementation / acceptance:** Validated rate-limit/retry/pagination fields where server supplies them, optional unknown; no fabricated header defaults.

### 8.6 Qualify metrics and tracing integration

**Implementation / acceptance:** Explicit hooks, bounded labels and no mandatory telemetry/server; no collection of user payloads.

### 8.7 Bound and redact structured diagnostics serialization

**Implementation / acceptance:** Implement bounded structured traversal, consistent sensitive-field redaction and a safe public diagnostic export.

**Reported issue:** [#115](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/115) — [Python SDK][P2] Bound and redact structured diagnostics serialization. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

safe_error_text stringifies an entire value before truncating; structured error details may be large or contain nested credentials.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/errors.py#L8-L21

**Required verification:**

- Exercise deeply nested and oversized error objects with sensitive fields; assert bounded redacted output.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 8.8 Separate route templates from observer resource identifiers

**Implementation / acceptance:** Support normalized route labels and opt-in sanitized detail; avoid query strings and credentials.

**Reported issue:** [#116](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/116) — [Python SDK][P2] Separate route templates from observer resource identifiers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Observed paths can contain high-cardinality resource IDs; exposing raw paths in telemetry can create cardinality and privacy problems.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L350-L440

**Required verification:**

- Observe many unique item IDs and verify stable bounded route labels with no sensitive values.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 8.9 Add async-safe observer delivery

**Implementation / acceptance:** Define observer execution contract, add optional async observer or bounded dispatch and isolate observer failure.

**Reported issue:** [#117](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/117) — [Python SDK][P2] Add async-safe observer delivery. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A synchronous user observer can block the async request loop or impose unbounded latency.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L52-L60

**Required verification:**

- Inject a slow/failing observer and verify event-loop responsiveness and original request semantics.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 8.10 Expose typed rate-limit and pagination response headers

**Implementation / acceptance:** Add an immutable allowlisted response metadata interface with typed accessors and avoid exposing credential-bearing headers.

**Reported issue:** [#118](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/118) — [Python SDK][P2] Expose typed rate-limit and pagination response headers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

ForgeResponse exposes limited metadata; clients cannot reliably react to standard Retry-After, ETag or quota headers on success.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/models.py

**Required verification:**

- Test header casing, absent fields, malformed values and backwards-compatible response construction.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 9.0 CRUD named operations and API contract

**Priority:** P0. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/models.py; contract-tests/test_against_main.py; PYTHON_LIBRARY.md.

**Contract:** Typed application methods consume main's canonical routes and errors, not client-inferred authorization or operation effects.

**Dependencies:** 3–7; feeds 10–11, 22–23.

### 9.1 Qualify health and metadata

**Implementation / acceptance:** Health/readiness distinction per main, project metadata capabilities and typed error if disabled; no assumption of server availability from liveness.

### 9.2 Qualify list/get/create/update/delete

**Implementation / acceptance:** Correct method, path, filter and payload shapes, resource IDs encoded, status and ownership errors preserved.

### 9.3 Qualify named RPC operations

**Implementation / acceptance:** Declared /api/<project>/v1/rpc/<operation> path, explicit payload and optional approved idempotency contract; never infer arbitrary operation safety.

### 9.4 Preserve partial update vs replace

**Implementation / acceptance:** PATCH and explicit PUT replace semantics, distinguish missing and null fields, main owns authorization/validation.

### 9.5 Handle conflicts and denied access

**Implementation / acceptance:** Stable HTTPError status/detail/request ID and typed subclasses where designed; no client-side bypass of server policy.

### 9.6 Maintain contract fixture matrix

**Implementation / acceptance:** CRUD, RPC idempotency, tenant denial, invalid payload, response errors, previous compatible server versions and unsupported features.

## 10.0 Offset cursor pagination and traversal

**Priority:** P0. **Ownership / inspect:** json_api_forge/pagination.py; json_api_forge/client.py; tests/test_v052_pagination.py.

**Contract:** Pagination is on-demand bounded traversal with explicit offset/cursor contract and checkpoint; no implied snapshot consistency.

**Dependencies:** 6, 7, 9.

### 10.1 Keep offset default and cursor explicit

**Implementation / acceptance:** Offset mode accepts validated nonnegative offset, cursor mode only configured server resource; reject conflicting offset/sort.

### 10.2 Preserve filters across pages

**Implementation / acceptance:** Immutable original params, bounded page_size/max_items, server continuation validated, no accidental duplicate query mutation. **Verification evidence:** On Linux CPython 3.12.14, HTTPX 0.28.1 MockTransport, six filter cases failed on `41ace0340f6c96f5bbe923eac34876ffb261a4e7`. After snapshotting repeated filter values in `json_api_forge/pagination.py`, `python -m pytest -q tests/test_v052_pagination.py` passed 84 cases. Both clients retain list values across pages and preserve repeated HTTPX query keys. Live server and platform matrix pending.

### 10.3 Fetch lazily and bound one page

**Implementation / acceptance:** No prefetch after early stop/cancel, buffer one bounded response, close stream and stop at max_items.

### 10.4 Detect malformed or repeated continuation

**Implementation / acceptance:** Require expected list/object and valid cursor/offset/has_more metadata; fail typed with request ID, no infinite traversal. **Verification evidence:** On Linux CPython 3.12.14, HTTPX 0.28.1 MockTransport, `python -m pytest -q tests/test_v052_pagination.py` passed 78 cases including malformed offset and cursor metadata, cycles, request IDs and short pages. See 10.8 for scope.

### 10.5 Define checkpoint semantics

**Implementation / acceptance:** Resume with explicit page mode, filter/order/resource identity and cursor or offset; no false snapshot guarantee under concurrent mutation. **Verification evidence:** On Linux Python 3.12.14, HTTPX 0.28.1, six checkpoint tests failed before implementation at 560ec23. With the page API in client.py, models.py and pagination.py on f48f19fb9eb3372e63c22e9554c17c0d464b3610, `python -m pytest -q tests/test_v052_pagination.py` passed 106 cases, including interrupted traversal, sync/async resume and query mismatch rejection with MockTransport.

### 10.6 Qualify snapshot consistency only with server support

**Implementation / acceptance:** Main cursor ordering contract and updates may move rows; explicit snapshot token/version only if supported, otherwise documented non-goal.

### 10.7 Add configurable page-request ceiling and elapsed-time budget

**Implementation / acceptance:** Introduce independent max_pages and traversal deadline with resumable cursor/offset information. **Verification evidence:** Partial at 924b65f plus json_api_forge/pagination.py and client.py. Linux Python 3.12, tests/test_v052_pagination.py. Thirteen regressions failed before implementation and passed after for sync and async page limits, continuation and late responses. The deadline applies at page boundaries. Hosted CI pending.

**Reported issue:** [#120](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/120) — [Python SDK][P2] Add configurable page-request ceiling and elapsed-time budget. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

max_items bounds yielded rows, but one-row pages can require up to one million HTTP requests.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/pagination.py#L9-L79

**Required verification:**

- Use a one-item-per-page fixture and verify the iterator stops at the configured page budget.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 10.8 Validate offset and continuation metadata against request

**Implementation / acceptance:** Validate echoed offset/total semantics and detect non-advancing or inconsistent pages without requiring optional fields.

**Reported issue:** [#121](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/121) — [Python SDK][P2] Validate offset and continuation metadata against request. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

At `12c3b83c87229189e6513cccba51343aebbcd027`, 28 new tests failed because traversal ignored echoed offsets, totals and continuation flags. **Verification evidence:** With `json_api_forge/pagination.py` updated, both clients reject inconsistent metadata before yielding and follow valid short pages (10.4). Compared CRUD, Mongo and datasource shapes against main `b57a7a5ced06cfdc0e13e1f493cb0d9b363af2e8` by source inspection. Live server and SDK CI pending.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/pagination.py#L45-L79

**Required verification:**

- Return stale offsets, inconsistent totals and valid pages; verify typed failure and complete traversal.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 10.9 Make pagination resumable with explicit checkpoint state

**Implementation / acceptance:** Expose opaque checkpoint state with mode, cursor/offset and stable query identity; reject mismatched resumes. **Verification evidence:** Local checks in 10.5 passed. Hosted SDK CI pending for #122.

**Reported issue:** [#122](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/122) — [Python SDK][P2] Make pagination resumable with explicit checkpoint state. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Iterator consumers cannot persist a first-class continuation checkpoint after interrupted processing.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/pagination.py#L9-L79

**Required verification:**

- Interrupt after a page and resume with a stored checkpoint without skipping or replaying committed pages.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 10.10 Support snapshot-consistent pagination contracts

**Implementation / acceptance:** Expose documented stable-sort and snapshot/cursor options when supported by server; do not promise snapshot behavior otherwise.

**Reported issue:** [#123](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/123) — [Python SDK][P2] Support snapshot-consistent pagination contracts. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Offset traversal against changing collections can skip or repeat items; SDK should make consistency tradeoffs visible.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/pagination.py#L45-L79

**Required verification:**

- Mutate data during traversal and test supported consistency modes against the server contract.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 10.11 Record existing traversal contract

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** PYTHON_LIBRARY.md documents offset/cursor and one bounded response; no snapshot guarantee.

## 11.0 Atomic batch and bulk outcome contracts

**Priority:** P0. **Ownership / inspect:** json_api_forge/pagination.py; json_api_forge/client.py; json_api_forge/enterprise.py; tests/test_v052_pagination.py; tests/test_python_enterprise.py.

**Contract:** Atomic server batch is a single non-auto-replayed request; cluster bulk is independently scheduled and may partially succeed.

**Dependencies:** 5–7, 9, 10; feeds 15.

### 11.1 Preserve one server atomic batch

**Implementation / acceptance:** 1–5000 object payloads SDK ceiling, server max_batch_size may lower; one /_batch request, no automatic split or retry.

### 11.2 Distinguish batch from cluster bulk

**Implementation / acceptance:** Batch all-or-nothing server transaction; bulk independently scheduled items may partially succeed and preserve order.

### 11.3 Validate batch response and per-item outcomes

**Implementation / acceptance:** Exact response type/count/identity, typed partial or mismatch error, no false success if server returns unexpected shape.

### 11.4 Handle uncertain batch outcome

**Implementation / acceptance:** Lost response after commit cannot assume rollback, reconcile by application identifiers before explicit resubmission.

### 11.5 Qualify body and count budgets

**Implementation / acceptance:** Combine configured request byte ceiling and batch item limit, reject nonobjects and invalid payload before network.

### 11.6 Exercise real server batch fixture

**Implementation / acceptance:** Valid and invalid row, rollback, permission and size failures; sync/async parity, no hidden retries.

### 11.7 Add typed per-item batch outcome validation

**Implementation / acceptance:** Create typed batch result parsing with count/index validation and documented atomic versus partial semantics.

**Reported issue:** [#124](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/124) — [Python SDK][P2] Add typed per-item batch outcome validation. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

batch_payload validates inputs but batch response shape and failure details need explicit per-item contract for reliable callers.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/pagination.py#L82-L92

**Required verification:**

- Return partial, malformed, reordered and complete responses; verify callers cannot mistake failures for success.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 11.8 Record existing atomic batch contract

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** PYTHON_LIBRARY.md describes 1–5000 payloads, one request, no automatic retry.

## 12.0 Enterprise endpoint and cluster lifecycle

**Priority:** P0. **Ownership / inspect:** json_api_forge/enterprise.py; tests/test_cluster_lifecycle.py; tests/test_night_cluster.py.

**Contract:** Cluster endpoints have independent validated origin/credential/transport and transactional ownership; health does not establish consistency.

**Dependencies:** 2–4, 7; feeds 13–15.

### 12.1 Validate endpoint identity

**Implementation / acceptance:** Unique endpoint name/base URL/weight and transport options, reject duplicate/invalid values and credential leakage in repr.

### 12.2 Separate client factory and ownership

**Implementation / acceptance:** Custom factory supported with explicit lifetime/transport contract, no double close or partial constructed cluster leak.

### 12.3 Construct cluster transactionally

**Implementation / acceptance:** Track successfully created clients and close all on later failure, preserve original exception and bounded cleanup.

**Verification evidence:** Partial for 12.3 and 12.7. Linux x86_64 CPython 3.13.5, 5f2bda74401d05951181493657fcbed5577d60b3 plus enterprise.py. Six cases in tests/test_cluster_lifecycle.py failed before implementation. `pytest -q --cov=json_api_forge --cov-report=json` passed 347, skipped 4. Factory failure at the second or fourth endpoint closed each earlier client once, preserved the original failure even with a cleanup error and drained async cleanup on repeated cancellation. Async rollback requires awaited AsyncForgeCluster.create. Direct synchronous construction of AsyncForgeCluster cannot await disposal. Factories must supply distinct clients with bounded close methods. CI pending.

### 12.4 Qualify sync/async context manager

**Implementation / acceptance:** Close every owned endpoint transport exactly once, cancellation-safe cleanup, no request after cluster closed.

### 12.5 Define endpoint health source

**Implementation / acceptance:** Read-only health status distinct from circuit state and routing decision; no claim distributed consistency from health response.

### 12.6 Preserve independent endpoint credentials

**Implementation / acceptance:** Explicit per-endpoint trust store/timeout/auth, never reuse key or session across unapproved origins.

### 12.7 Implement cluster endpoint construction rollback

**Implementation / acceptance:** Make construction transactional and dispose already-created clients on failure; define async construction ownership.

**Reported issue:** [#97](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/97) — [Python SDK][P2] Implement cluster endpoint construction rollback. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Constructing several clients in a comprehension has no explicit rollback if a later factory fails.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L112-L142

**Required verification:**

- Inject failure on the second and last client and verify every earlier transport closes exactly once.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 12.8 Support per-endpoint transport configuration

**Implementation / acceptance:** Add typed, validated endpoint transport options and ensure secret-safe representation; preserve custom factory behavior.

**Reported issue:** [#102](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/102) — [Python SDK][P2] Support per-endpoint transport configuration. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Default cluster construction exposes limited endpoint configuration; operators otherwise need custom factories for TLS and timeouts.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L112-L142

**Required verification:**

- Verify distinct endpoint timeout and trust-store settings are passed to the correct clients.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 13.0 Weighted routing and circuit breaker state

**Priority:** P0. **Ownership / inspect:** json_api_forge/enterprise.py; tests/test_python_enterprise.py; tests/test_night_cluster.py.

**Contract:** Weighted rendezvous and breaker state are deterministic and concurrency-safe; cooldown/half-open admission and observability are bounded.

**Dependencies:** 12; feeds 14–15.

### 13.1 Define routing strategies

**Implementation / acceptance:** Ordered fallback and weighted rendezvous, deterministic key hash and stable tie break; validate weight domain and no hidden random selection.

### 13.2 Preserve endpoint affinity

**Implementation / acceptance:** Stable routing key and limited remapping after membership change, do not encode sensitive raw keys into logs.

### 13.3 Define breaker state machine

**Implementation / acceptance:** Closed/open/half-open with monotonic recovery, atomic failure counters, bounded half-open probes and all-open policy.

**Verification evidence:** See 13.7 for the revision, deterministic concurrency fixtures, commands and limits.

### 13.4 Classify breaker outcomes

**Implementation / acceptance:** Transport/transient dependency errors vs auth/validation/application failures; only eligible failures degrade endpoint state.

**Verification evidence:** See 14.3 for shared HTTP classification, commands and scope.

### 13.5 Qualify concurrency safety

**Implementation / acceptance:** Sync locking and async ownership prevent admission race, no blocking lock across I/O; deterministic clock/race fixture.

**Verification evidence:** See 13.7 for the revision, deterministic concurrency fixtures, commands and limits.

### 13.6 Expose read-only observability

**Implementation / acceptance:** State, failure count, cooldown and transition, bounded redacted fields; no control mutation from observer.

### 13.7 Implement half-open circuit-breaker admission

**Implementation / acceptance:** Add atomic half-open probe admission, bounded cooldown and deterministic all-open behavior in both clients.

**Reported issue:** [#95](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/95) — [Python SDK][P2] Implement half-open circuit-breaker admission. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

When recovery time expires, concurrent requests can all probe the same endpoint; when all circuits are open the oldest is selected regardless of cooldown.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L144-L181

**Required verification:**

- Race multiple requests at recovery time and verify a bounded number of probes with correct state transitions.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** Local 13.3, 13.5 and 13.7 on Linux x86_64 at 912645b403b6b9963030b2d78234992f5692743b plus enterprise.py. All three tests/test_cluster_recovery.py tests failed before implementation. At simulated recovery, one blocked probe excluded 12 competing calls in both modes. Failed sync recovery restarted cooldown, async cancellation released admission, and a stale success could not close a newer open circuit. Locks protect state only. `python -m pytest -q tests` passed 460, skipped 4 on each CPython 3.10–3.14. On 3.13.5 `pytest -q --cov=json_api_forge --cov-report=json` reached 94.00%, critical gates passed. Admission is per cluster, excludes explicit health checks and permits client retries inside one probe. Hosted CI pending.

### 13.8 Correct weighted rendezvous distribution

**Implementation / acceptance:** Use a documented weighted rendezvous scoring formula with deterministic hashing and numerical guards.

**Reported issue:** [#96](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/96) — [Python SDK][P2] Correct weighted rendezvous distribution. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Multiplying a uniform hash integer by weight is not standard weighted rendezvous hashing and can bias routing shares.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L153-L168

**Required verification:**

- Check observed shares across a large deterministic key corpus and verify limited remapping on endpoint changes.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 13.9 Add circuit-breaker state observability

**Implementation / acceptance:** Provide read-only state snapshots and structured transition notifications with bounded, redacted fields.

**Reported issue:** [#99](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/99) — [Python SDK][P2] Add circuit-breaker state observability. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Endpoint failure counters and circuit state are internal; production operators need visibility into routing degradation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L170-L181

**Required verification:**

- Force open, half-open and recovered states and assert snapshots and events match actual decisions.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 14.0 Cluster failover consistency and total budgets

**Priority:** P0. **Ownership / inspect:** json_api_forge/enterprise.py; json_api_forge/options.py; tests/test_night_cluster.py.

**Contract:** Failover is bounded by shared deadline, attempts and explicit replay/consistency domain; no cross-store duplicate mutation assumption.

**Dependencies:** 7, 12, 13.

### 14.1 Restrict mutation failover by default

**Implementation / acceptance:** Unknown/independent idempotency domains cannot safely replay a committed mutation across endpoints; explicit shared domain and operation contract required.

**Verification evidence:** See 7.4 for revision, fixture, command and limits. The two-endpoint tests include exhausted explicit RPC retries and default PUT, DELETE, POST and PATCH. Default requests do not fail over mutations. See 14.7 for explicit shared ledger routing.

### 14.2 Share total request budget

**Implementation / acceptance:** Cluster attempt ceiling and monotonic remaining time across endpoint retries/backoff, no multiplicative unbounded delay.

**Verification evidence:** See 14.8 for the revision, deterministic two-limit fixture, commands, results and limitations.

### 14.3 Define safe failover error classes

**Implementation / acceptance:** Only documented transient failures and allowed operation replay; permanent TLS/auth/validation/protocol errors not indiscriminately retried.

**Verification evidence:** 13.4 and 14.3 on Linux x86_64 at 7267cd02cd9cbc89ed39444f290c470d69e6dbb1 plus client.py and enterprise.py. In tests/test_cluster_classification.py 12 of 20 initial negative cases failed before correction. All 26 now pass including sync/async positive controls for HTTP 502, 503 and 504. Duplicate JSON on 503 stops same-host retry and failover. Other HTTP errors do not trip circuits. See 7.4 and 14.1 for existing transport and replay gates. `python -m pytest -q tests` passed 486, skipped 4 per CPython 3.10–3.14. On 3.13.5 `pytest -q --cov=json_api_forge --cov-report=json` reached 94.00%, critical gates passed. Explicit per-client status policies remain independent. Mock transport only, hosted CI pending.

### 14.4 Preserve request and routing identity

**Implementation / acceptance:** Same request ID and allowed idempotency key, endpoint attempt ordering recorded; no credentials in diagnostic.

### 14.5 Handle all endpoints unavailable

**Implementation / acceptance:** Typed ForgeClusterUnavailable and structured redacted attempt summaries, distinct deadline/circuit/no-safe-replay causes.

### 14.6 Qualify independent store failure

**Implementation / acceptance:** Two isolated mock/server endpoints, committed first mutation/lost response, assert no unsafe duplicate write, explicit shared-domain tests.

### 14.7 Protect cluster failover across independent idempotency stores

**Implementation / acceptance:** Keep mutation failover disabled by default. Both the endpoint and transactional RPC must opt into the same shared_idempotency_domain. Preserve the command, request ID and idempotency key across attempts.

**Reported issue:** [#94](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/94) — [Python SDK][P1] Protect cluster failover across independent idempotency stores. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

A request ID or idempotency key is not a cross-endpoint consistency guarantee if cluster members use independent state.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L183-L202

**Required verification:**

- Use two endpoints with independent stores and lost first response; verify only documented safe failover is possible.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At 8de528b223a90eabf55a2936f51b57279529da46 on Linux CPython 3.12.14, `python -m pytest -q tests/test_mutation_replay.py tests/test_cluster_budget.py` passed 52 cases. Both clients simulated a lost RPC response. No independent endpoint saw the write. Only a peer in the explicitly named domain could replay the same body, key and request ID. Mock transports cannot prove an operator actually shares the SQL ledger. [SDK build](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53179801377) passed.

### 14.8 Add cluster-wide request deadline and failover attempt budget

**Implementation / acceptance:** Expose total cluster latency/attempt limits and propagate remaining time to clients.

**Reported issue:** [#98](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/98) — [Python SDK][P2] Add cluster-wide request deadline and failover attempt budget. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Sequential endpoint attempts can multiply the per-client retry budget across all hosts.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L183-L202

**Required verification:**

- Use multiple slow endpoints and retries; assert a single bounded deadline and useful failure diagnostics.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** 14.2 and local 14.8, Linux x86_64 at ac74b2540e3832b3464991d5d05df8dfb66f580c plus cluster budget changes. All 15 new tests in tests/test_cluster_budget.py failed before implementation. With three mock endpoints, two local attempts each, HTTP 503 and one simulated second per send, both sync and async stopped after first, first, second under either cap. Read timeouts fell from 3 to 2 to 1 seconds under the shared deadline. `python -m pytest -q tests` passed 455, skipped 4 per CPython 3.10–3.14. On 3.13.5 `pytest -q --cov=json_api_forge --cov-report=json` reached 93.91% and critical gates passed. No live latency claim. Custom transports and cleanup can exceed elapsed time. Hosted matrix pending.

### 14.9 Expose structured cluster failure diagnostics

**Implementation / acceptance:** Attach typed endpoint attempt summaries to ForgeClusterUnavailable while retaining a redacted string message.

**Reported issue:** [#104](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/104) — [Python SDK][P2] Expose structured cluster failure diagnostics. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Cluster failures are aggregated into one string, which limits programmatic recovery and per-endpoint analysis.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L183-L202

**Required verification:**

- Test multiple failure causes, preserve endpoint order and ensure sensitive values are omitted from diagnostics.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

**Verification evidence:** Local 14.9 on c84be0d5a85c2c6f65fd8bbe6d3f30b866415157 plus diagnostic changes. Both tests/test_cluster_diagnostics.py cases exposed private fixture values before the fix. A timeout followed by HTTP 503 now produces ordered index-only records without remote or configured text. On Linux x86_64 `python -m pytest -q tests` passed 457, skipped 4 on each CPython 3.10–3.14. 3.13.5 coverage 93.98% with critical gates passing. Hosted CI pending. Scope excludes raw exception chains and observer events. During verification all-open routing bypassed cooldown, tracked in 13.7.

## 15.0 Bulk scheduling cancellation and recovery

**Priority:** P0. **Ownership / inspect:** json_api_forge/enterprise.py; json_api_forge/_io.py; tests/test_async_transport_cleanup.py; tests/test_night_cluster.py.

**Contract:** Bulk scheduler bounds both input and in-flight work, orders partial outcomes and owns cancellation; completed effects cannot be rolled back by cancellation.

**Dependencies:** 11–14.

### 15.1 Bound input and in-flight work

**Implementation / acceptance:** Default max bulk inputs 10000 documented, active workers and queued futures separately capped; do not materialize arbitrary infinite input.

**Verification evidence:** 15.1, 15.3 and partial 15.7, c003b8edc8898f010648394201cecce17f5b37b3 versus this enterprise.py change. Debian 13 x86_64, AMD EPYC 7763, CPython 3.13.5, HTTPX 0.29.0. `pytest -q --cov=json_api_forge --cov-report=json` passed 295, skipped 4. tests/test_bulk_window.py holds item zero until item four, checks 10,000 ordered results including one failed row at width four, and prevents a queued write after a cancelled item. The baseline started that write.

A separate single-process run per variant used 100,000 items, max_items=100000 and width four. Sync mocked request returned each row index. Async operations waited on one event until the first task started, then returned a constant. All indices and results matched. Linux getrusage(RUSAGE_SELF).ru_maxrss fell from 236820 to 69588 KiB sync and 189656 to 38396 KiB async. Outstanding async item tasks fell from 100000 to 4. These are single local observations without network I/O. Input and result lists still scale with item count. Platform CI pending.

### 15.2 Preserve ordered outcomes

**Implementation / acceptance:** Stable original index, per-item success/error and identity even under out-of-order completion; bounded summary and explicit partial state.

### 15.3 Cancel and join owned async siblings

**Implementation / acceptance:** Outer or individual task cancellation cancels and waits siblings; close resources before re-raising, committed effects remain committed.

**Verification evidence:** See 15.1. tests/test_cluster_lifecycle.py and tests/test_night_cluster.py passed repeated cancellation, item cancellation and sibling cleanup tests in the same run.

### 15.4 Define sync cancellation limits

**Implementation / acceptance:** No false claim threads can be killed; stop scheduling, bounded timeouts and cleanup, report completed vs unknown items.

### 15.5 Provide explicit failed-item resume

**Implementation / acceptance:** Only selected retryable unresolved items and stable key mapping, never resend known successful writes or automatically replay unsafe mutation.

### 15.6 Bound health probe concurrency

**Implementation / acceptance:** Per-endpoint and overall deadline, bounded active probes, no sequential head-of-line blocking; preserve results and ownership.

### 15.7 Bound bulk scheduling queue memory

**Implementation / acceptance:** Use bounded in-flight scheduling and preserve result order and per-item error handling.

**Reported issue:** [#100](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/100) — [Python SDK][P2] Bound bulk scheduling queue memory. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Bulk creation materializes inputs and submits every future immediately despite max_workers limiting only active execution.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L220-L254

**Required verification:**

- Process maximum-size input with slow workers; assert bounded queued tasks and exact ordered outcomes.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 15.8 Define bulk partial-success recovery API

**Implementation / acceptance:** Provide documented failed-index retry/resume helpers with stable idempotency key mapping and no automatic unsafe replay.

**Reported issue:** [#101](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/101) — [Python SDK][P2] Define bulk partial-success recovery API. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

BulkResult records outcomes but callers need a safe way to resume failed items without repeating completed writes.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L66-L76

**Required verification:**

- Create mixed successful and failed items; resume selected retryable items and verify successful ones are not resent.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 15.9 Prevent sequential health check head-of-line blocking

**Implementation / acceptance:** Provide bounded parallel health probes with per-endpoint and overall deadlines.

**Reported issue:** [#103](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/103) — [Python SDK][P2] Prevent sequential health check head-of-line blocking. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Sync health_all iterates endpoints sequentially; one slow endpoint delays visibility into the others.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/enterprise.py#L256-L264

**Required verification:**

- Use a slow failed host and healthy host; verify both outcomes are returned within the configured budget.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 16.0 Control plane transport and credentials

**Priority:** P0. **Ownership / inspect:** json_api_forge/control_plane.py; json_api_forge/client.py; tests/test_python_control_plane.py; tests/test_async_session_races.py.

**Contract:** Control plane uses distinct session namespace, exact tokens and generation-safe auth adoption; never replay management writes automatically.

**Dependencies:** 2–7; feeds 17–21.

### 16.1 Preserve separate management namespace

**Implementation / acceptance:** /__forge/editor/v1 only, explicit server capability and configured HTTPS/loopback policy; application API keys not accepted as sessions.

### 16.2 Validate exact token types

**Implementation / acceptance:** jfe_session, jfi invitation and jfc ticket patterns/lengths; no token logging or persistence, do not reuse across roles/origins.

### 16.3 Adopt auth response transactionally

**Implementation / acceptance:** Validate response object and access token/session metadata before replacing prior session; remove adopted token from public returned payload. **Verification evidence:** Linux x86_64, Python 3.12.14, HTTPX 0.28.1. Six tests failed at 6ed1c0badbbb987ea3c5978a73cae539e51fcbbd. After json_api_forge/control_plane.py changes, `python -m pytest -q tests/test*session* tests/test_python_control_plane.py` passed 26 tests. Sync and async mocks cover malformed and valid payloads, old bearer retention and new bearer use. `PYTHONPATH=../main python -m pytest -q contract-tests/test_against_main.py` passed founder setup and protected calls against main 9154584f8c562c5ab8326c17b382037a312fdc6b (ASGI, SQLite).

### 16.4 Guard session generations

**Implementation / acceptance:** Login/logout/401/close and concurrent response revision, old response cannot resurrect cleared session; preserve documented sync thread safety. **Verification evidence:** On 5b05a35b6ebcb74c3946e534e0ce96b1625eacb5, tests/test_sync_session_races.py reproduced two failures (late 401 and logout). With json_api_forge/control_plane.py locking snapshots and transitions, `python -m pytest -q tests/test*session* tests/test_python_control_plane.py` passed 29 tests including concurrent login, logout and bearer replacement. Linux x86_64, Python 3.12.14, HTTPX 0.28.1, MockTransport. Callers own shutdown coordination.

### 16.5 Handle expiry and reauthentication

**Implementation / acceptance:** Typed session error and explicit caller login; clear only affected current session, no automatic mutation replay or hidden password storage.

### 16.6 Qualify founder and worker flows

**Implementation / acceptance:** Setup status, one-time founder, invitation register/login/logout; exact server response and denied/disabled paths using pinned main.

### 16.7 Validate authentication response before replacing an existing session

**Implementation / acceptance:** Validate complete authentication payload and token before committing session transition; document prior-session behavior on failure.

**Reported issue:** [#130](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/130) — [Python SDK][P1] Validate authentication response before replacing an existing session. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

The control client checks the token, bearer type, expiry, profile and authentication revision before replacing a session. Invalid responses preserve the active session.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/6a631a807d511d54f695338e5773948779e84714/json_api_forge/control_plane.py#L376-L395

**Required verification:**

- Return missing, malformed and valid token responses with an existing session; assert deterministic transition and no token exposure.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** The 6.7 run at 6a631a8 included tests/test_session_adoption.py. With a prior session active, login, invitation registration and founder setup retained it after missing or malformed fields and HTTP 401. Both clients replaced it after a valid response. The fixture verified subsequent authorization and checked response and error representations for token exposure. [SDK CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53178794555) passed. The adoption tests use synthetic credentials and mock HTTP.

### 16.8 Provide explicit expired-session handling

**Implementation / acceptance:** Map authentication failure to typed session-expired state and clear only the matching session revision where appropriate.

**Reported issue:** [#131](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/131) — [Python SDK][P2] Provide explicit expired-session handling. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

SDK callers need to distinguish session expiry from insufficient permissions and avoid retrying invalid credentials blindly.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L222-L248

**Required verification:**

- Exercise expired session, forbidden operation and concurrent reauthentication; verify only stale session is affected.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_python_control_plane.py tests/test_*session_races.py tests/test_session_adoption.py` passed in a 160-test selection. An authenticated 401 raised ForgeSessionExpired and cleared only matching credentials in `json_api_forge/control_plane.py`. A 403 and delayed stale responses preserved the session. The ASGI contract test also passed against main aac8b09b70ab9af51640a58fecb62ba171864ad6 and the older pinned server. No external identity provider was used. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311).

### 16.9 Add sync control-plane thread-safety contract

**Implementation / acceptance:** Document non-thread-safe usage or synchronize credential snapshots and transitions without holding locks during network IO.

**Reported issue:** [#132](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/132) — [Python SDK][P2] Add sync control-plane thread-safety contract. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Session token and revision are mutable shared state; synchronous callers need explicit ownership/thread safety guarantees.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L198-L238

**Required verification:**

- Race login, logout and authenticated calls across threads; verify no mixed token or stale adoption.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** Local thread and task races passed as recorded in 16.4. Hosted SDK CI pending.

### 16.10 Record control-plane token formats

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** json_api_forge/control_plane.py declares session/invitation/call prefixes and exact regexes.

## 17.0 Control-plane projects documents and capability preflight

**Priority:** P0. **Ownership / inspect:** json_api_forge/control_plane.py; contract-tests/test_against_main.py; tests/test_python_control_plane.py.

**Contract:** Project/document API preserves scoped path, optimistic revision, typed conflicts and capabilities; main remains semantic validator.

**Dependencies:** 3, 6, 7, 16.

### 17.1 Qualify profile and capability reads

**Implementation / acceptance:** Typed object shape, supported features/project scope, explicit older server/unavailable; advisory preflight not authorization.

### 17.2 Qualify project and document listing

**Implementation / acceptance:** Encode project and document category/path safely, bounded response and no traversal/cross-origin URL.

### 17.3 Preserve optimistic save contract

**Implementation / acceptance:** Expected SHA-256 revision, exact UTF-8 content, typed conflict and server response revision; no force overwrite or automatic retry.

### 17.4 Validate project command semantics

**Implementation / acceptance:** create_project/validate_project explicit action and scope, server schema/merge authoritative; successful save not deployment success.

### 17.5 Handle disabled features

**Implementation / acceptance:** Capabilities for graph/hooks/database/collaboration/calls and project creation, no claim capability guarantees permission.

### 17.6 Test real server compatibility

**Implementation / acceptance:** Disposable project, fetch/edit/conditional save/validate, conflict, missing/denied path and async parity.

### 17.7 Expose conditional document save conflicts as typed errors

**Implementation / acceptance:** Add typed revision-conflict exception/result with safe current revision information and a documented fetch/merge/retry flow.

**Reported issue:** [#129](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/129) — [Python SDK][P2] Expose conditional document save conflicts as typed errors. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Save uses expected_sha256, but callers need explicit conflict metadata rather than generic HTTP failure handling.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L386-L394

**Required verification:**

- Race two clients saving the same revision; assert actionable conflict and no silent overwrite.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `1a6f54e8372b94d55c4aac8f5410a89da896fe8b` on Debian 13 with Python 3.12.14, two async clients submitted different bytes for the same base against main `2461e857c8dd8b5d630f3c885d7c058229644884` via `PYTHONPATH=/workspace/JSON-API-Forge python -m pytest -q contract-tests/test_against_main.py`. Exactly one succeeded and the stored bytes matched the winner. The other raised ForgeDocumentConflict. Sync and async tests in tests/test_python_control_plane.py also cover legacy replies with no current revision. Always refetch before merging. [SDK build](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53260234289) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53260234243) passed.

### 17.8 Add capability-aware control-plane operation preflight

**Implementation / acceptance:** Provide optional capability snapshot/preflight with refresh/invalidation while treating server authorization as authoritative.

**Reported issue:** [#134](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/134) — [Python SDK][P2] Add capability-aware control-plane operation preflight. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

SDK operations are exposed uniformly even when a deployment disables particular capabilities or is read-only.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L365-L398

**Required verification:**

- Connect to restricted and unrestricted deployments; verify predictable client diagnostics and no local authorization bypass.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 18.0 Control-plane identity roles membership and audit

**Priority:** P0. **Ownership / inspect:** json_api_forge/control_plane.py; tests/test_python_control_plane.py; contract-tests/test_against_main.py.

**Contract:** Role/membership/invitation/audit payloads preserve scope and server authority; secrets never logged, sync/async behavior consistent.

**Dependencies:** 16, 17.

### 18.1 Qualify profile updates

**Implementation / acceptance:** Explicit allowed fields, server validation and scope; no credentials included in arbitrary profile response.

### 18.2 Qualify roles and membership APIs

**Implementation / acceptance:** Ranks, permissions, allow/deny/document/database scopes and memberships payload fidelity; server delegation authoritative. **Verification evidence:** Partial for #80 at 0dd2830b56fe6afae5a9d42fe40bb5e8ddd7b986 plus control_plane.py. Both clients rejected the new keyword before implementation. Linux Python 3.12.14 passed 34 tests in tests/test_python_control_plane.py including optional revision validation and 409 propagation. `python -m pytest -q contract-tests/test_against_main.py` passed against 22f1235d15afcb7027e7f4d791f61c02f9dbd060 with a 204 then stale 409, and against c1fa3cd6aaa6010fa49301638463dbfc789deac2 without revisions.

### 18.3 Qualify invitation creation

**Implementation / acceptance:** Role/project/expiry and one-time token validation, no accidental log/persistence or automatic repeat.

### 18.4 Qualify disabled member and revocation

**Implementation / acceptance:** 401/403 and expired/disabled semantics, session state transitions and no client-side authority elevation. **Verification evidence:** At 489497d9742aba4fff66066a00cc72902f1504d1 nine cases failed before adding inventory and revocation in control_plane.py. Linux CPython 3.12.14 passed 48 tests in tests/test_python_control_plane.py including late inventory and revocation responses. `python -m pytest -q contract-tests/test_against_main.py` passed against fa2a4be56d5a890970cffaf5f26a4ff1f60b706d (403 isolation, selective revocation and disabled-member 401) and c1fa3cd6aaa6010fa49301638463dbfc789deac2 (legacy 404).

### 18.5 Qualify audit retrieval

**Implementation / acceptance:** Explicit scoped project/limit, safe typed response and no secret exposure in automatic diagnostics.

### 18.6 Maintain sync/async control-plane parity

**Implementation / acceptance:** Methods, payloads, defaults, validation, errors and session state shared where possible; actual contract fixtures.

## 19.0 Collaboration database browse and call integration

**Priority:** P1. **Ownership / inspect:** json_api_forge/control_plane.py; PYTHON_LIBRARY.md; contract-tests/test_against_main.py.

**Contract:** Collaboration and read-only database browsing use explicit bounded scoped routes; call ticket/URL enables browser, not SDK media transport.

**Dependencies:** 16–18.

### 19.1 Qualify areas and messages

**Implementation / acceptance:** Project/area ID scoped, bounded list and post payload, explicit pagination support from server and no automatic message retry.

### 19.2 Qualify notes and attachments listing

**Implementation / acceptance:** Typed records and scope, bounded limits, no unbounded history fetch or local access inferred from metadata.

### 19.3 Qualify read-only database browser

**Implementation / acceptance:** Declared catalog alias/table/row filters, safe encoded identifiers, response limits and server authorization; no arbitrary SQL method.

### 19.4 Qualify call start/ticket

**Implementation / acceptance:** Explicit mode and area/call identity, token type exact, one-time use, no reusing application API credential.

### 19.5 Construct same-origin call URL

**Implementation / acceptance:** Validate path against call-client pattern, ticket in fragment only, no query/log or cross-host redirection, caller controls browser open.

### 19.6 Document signaling and client limits

**Implementation / acceptance:** v0.5.2 call-client revision 2 HTTP signaling, SDK does not itself carry audio/video, server and browser qualification separate.

### 19.7 Provide message history traversal in control-plane SDK

**Implementation / acceptance:** Expose server-supported history cursor/before parameters and a bounded iterator; align with server contract. **Verification evidence:** At 7426eac4430626d5135680b21feab7006043c892 the iterator was absent. With control_plane.py updated on Linux CPython 3.12.14, 32 tests in tests/test_python_control_plane.py passed, including sync and async MockTransport history. `python -m pytest -q contract-tests/test_against_main.py` passed against 1880f671c43fd9c8a95077b5d8e1fb6b383795eb (five messages across three pages and 410) and c1fa3cd6aaa6010fa49301638463dbfc789deac2 (legacy failure before yielding). At `f6f295f41ac008a78085f00930641c93835aa0d4`, [all 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53223873720), including the main contract. Repeating `python -m pytest -q tests/test_python_control_plane.py contract-tests/test_against_main.py` on Linux CPython 3.12.14 against main `3b85a2fa921d825c1168a9ebbd85be3c83d1e430` passed 69 tests. Both transports exercised cursor budgets and repeated-ID rejection with mocks. The real ASGI async client matched all five messages in reverse page order and handled an expired anchor with HTTP 410.

**Reported issue:** [#133](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/133) — [Python SDK][P2] Provide message history traversal in control-plane SDK. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

messages exposes limit but no continuation parameter, preventing reliable access to complete collaboration history.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L444-L455

**Required verification:**

- Populate several pages and verify sync and async clients can traverse complete history in stable order.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 20.0 Attachment upload and source identity

**Priority:** P0. **Ownership / inspect:** json_api_forge/control_plane.py; json_api_forge/_io.py; tests/test_async_attachment_io.py; tests/test_v051_security.py.

**Contract:** Upload source identity, snapshot and byte budget protect local I/O; multipart non-replayable, async workers owned and drained.

**Dependencies:** 2, 5, 7, 16, 19.

### 20.1 Open only regular source files

**Implementation / acceptance:** No-follow where supported, verify source identity before/after open and snapshot; reject symlinks/reparse/unsafe names, no arbitrary filesystem read.

### 20.2 Bound attachment size

**Implementation / acceptance:** Current default 25 MiB control plane, configurable exact type and hard ceiling, check before and during read, no giant allocation.

### 20.3 Preserve immutable upload snapshot

**Implementation / acceptance:** Detect change during read, only bounded snapshot sent; ensure multipart content length/filename safe and no replay.

### 20.4 Offload blocking file I/O in async path

**Implementation / acceptance:** Use owned worker and wait_owned cleanup on cancellation; no blocking event loop or premature file close while worker runs.

### 20.5 Qualify failure and uncertain commit

**Implementation / acceptance:** Cancel/timeout/response lost, close file and temp resources; server commit may have happened, explicit reconcile before resubmit.

### 20.6 Test cross-platform source boundaries

**Implementation / acceptance:** Linux/Windows/macOS file identity, no-follow/reparse behavior and actual limitations documented; synthetic temp files only.

## 21.0 Attachment downloads durability and destination policy

**Priority:** P0. **Ownership / inspect:** json_api_forge/control_plane.py; json_api_forge/_io.py; tests/test_async_attachment_io.py; tests/test_v051_security.py.

**Contract:** Download stages bounded bytes to explicit destination, validates integrity and distinguishes precommit from postcommit durability failure.

**Dependencies:** 2, 6, 16, 19.

### 21.1 Stream to private temporary file

**Implementation / acceptance:** Count bytes and optional digest while streaming, no full response in RAM for large approved download, close stream on cancellation. **Verification evidence:** At `d47627802a808936a475d5f8f736eea54a567d38` on Linux CPython 3.12.14, `python -m pytest -q tests/test_streaming_get.py` covered sync and async downloads in `json_api_forge/control_plane.py`. A digest mismatch preserved the previous destination. Cancelling an in-progress read removed private staging. Both installed clients wrote a 32 MiB loopback response with the expected byte count and SHA-256 on HTTPX 0.28.0 and 0.29.0. These were caller-supplied expectations. See 21.5 for the separate server metadata contract.

### 21.2 Confine destination identity

**Implementation / acceptance:** Explicit chosen path/root, no symlink/junction/parent replacement race; validate source/target identity and supported filesystem guarantees.

### 21.3 Make overwrite explicit

**Implementation / acceptance:** Fail if existing target unless approved policy, atomic replacement and preserve previous bytes on precommit error.

### 21.4 Distinguish atomic visibility from durability

**Implementation / acceptance:** Flush/fsync temporary, replace and fsync POSIX parent; postcommit failure typed as committed-but-durability-uncertain, no incorrect rollback claim. **Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_download_destination.py` passed in a 145-test selection. Both clients use `json_api_forge/control_plane.py:_atomic_save`. Injected file sync failure preserved prior bytes. Directory sync failure after atomic replacement preserved the new bytes and reported committed=True without a temporary file. The fixture simulates a filesystem error. Power loss remains untested. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

### 21.5 Verify server integrity metadata

**Implementation / acceptance:** Expected digest/length only if server provides trusted contract, mismatch rejects before publish; no fabricated authenticity from checksum alone. **Verification evidence:** At `1a6f54e8372b94d55c4aac8f5410a89da896fe8b` on Debian 13 with Python 3.12.14, the attachment contract against main `2461e857c8dd8b5d630f3c885d7c058229644884` via `PYTHONPATH=/workspace/JSON-API-Forge python -m pytest -q contract-tests/test_against_main.py` matched the selected attachment ID and upload digest to list metadata and downloaded the UTF-8 bytes using its size and SHA-256. This assumes a trusted metadata source. A matching checksum alone cannot authenticate the sender.

### 21.6 Qualify async cancellation and cleanup

**Implementation / acceptance:** Wait owned worker until safe, cleanup temp on precommit failure and report postcommit outcome; no unowned background writes. **Verification evidence:** At `a67694fb0403d9c8e4b4be93eb2eaa42c20280d7` on Debian 13, `python -m pytest -q tests` passed 752 tests on Python 3.10.22 and 3.12.14 with four skips per version. In tests/test_async_attachment_io.py two cancellations while blocked in file or directory sync waited for completion. A failed file sync left the old bytes and no temporary file. Successful publication retained the destination in ForgeAttachmentCommittedOnCancel. A later directory sync failure preserved ForgeAttachmentDurabilityError as its cause. Python 3.10 wrapped the original cancellation in its context. The installed wheel passed 737 tests per HTTPX version (0.28.0 and 0.29.0). Directory sync needs POSIX directory descriptors. [Build](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53295690740) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53295690704) passed.

### 21.7 Support memory-bounded streaming downloads

**Implementation / acceptance:** Provide sync and async context-managed iterators with total byte limits, cancellation-safe close and optional digest verification.

**Reported issue:** [#119](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/119) — [Python SDK][P2] Support memory-bounded streaming downloads. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Bounded content accumulation still holds full responses in memory; large permitted downloads need a streaming API with explicit ownership.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/client.py#L216-L253

**Required verification:**

- Download a large streamed fixture and verify bounded memory, early cancellation and checksum mismatch handling.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `d47627802a808936a475d5f8f736eea54a567d38` on Linux CPython 3.12.14, `python -m pytest -q tests/test_streaming_get.py` verified both context managers in `json_api_forge/client.py`, including byte overflow, mismatch, early exit and cancellation. In separate installed-wheel processes with a threaded loopback HTTP server, a 32 MiB download increased Linux ru_maxrss by 688 KiB sync and 8448–8516 KiB async across HTTPX 0.28.0 and 0.29.0. This includes the fixture server and measures peak growth from before the request, not a portable memory cap. Full suite 733 passed and 4 skipped. [SDK CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53223492722).

### 21.8 Make attachment overwrite policy explicit

**Implementation / acceptance:** Add overwrite=False option or explicit replacement policy with backwards-compatible transition and safe atomic implementation.

**Reported issue:** [#125](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/125) — [Python SDK][P2] Make attachment overwrite policy explicit. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Atomic save replaces an existing target without a caller-visible overwrite policy; applications may unintentionally overwrite local files.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L86-L122

**Required verification:**

- Attempt download to existing file and directory; verify opt-in replacement and preservation on refusal.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_download_destination.py` passed in a 145-test selection. Both clients use `json_api_forge/control_plane.py:_atomic_save`. With overwrite=False an existing name or one created during the request survived unchanged. Explicit replacement and no-overwrite creation both succeeded. Directories were rejected. The compatible default still replaces files, and the POSIX no-overwrite path requires hard links. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

### 21.9 Distinguish post-commit attachment durability failures

**Implementation / acceptance:** Report committed-but-durability-uncertain state separately and document recovery instead of implying no write occurred.

**Reported issue:** [#126](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/126) — [Python SDK][P2] Distinguish post-commit attachment durability failures. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Directory fsync occurs after os.replace; an exception may be reported although destination has already changed.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L103-L122

**Required verification:**

- Inject directory fsync failure after rename and assert accurate outcome and no temporary leak.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_download_destination.py` passed in a 145-test selection. Both clients use `json_api_forge/control_plane.py:_atomic_save`. A post-rename directory sync failure raised ForgeAttachmentDurabilityError with the resolved destination and original OSError cause. The message omitted the path. The file remained visible and the fixture found no temporary residue. Windows does not use the POSIX directory sync step. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

### 21.10 Support attachment destination identity confinement

**Implementation / acceptance:** Use descriptor-relative operations where supported and document conservative fallback behavior.

**Reported issue:** [#127](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/127) — [Python SDK][P1] Support attachment destination identity confinement. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Resolved parent and subsequent filesystem operations need a documented boundary against parent changes in shared directories.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L86-L122

**Required verification:**

- Exercise parent replacement and directory identity changes in a temporary sandbox; verify no writes outside intended destination.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `5df1545ed328cc8915be6f0457426b107a6a5d11` on Linux CPython 3.12.14, `python -m pytest -q tests/test_download_destination.py` passed in a 145-test selection. Both clients use `json_api_forge/control_plane.py:_atomic_save`. Replacing the parent during a download aborted publication. A POSIX swap after file sync left both original and replacement content intact and removed the staged file through the original descriptor. Path-only fallback platforms require trusted directories because rechecks cannot prevent every concurrent rename. [All 26 SDK jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53221939050).

### 21.11 Add attachment integrity contract for downloads

**Implementation / acceptance:** Expose optional expected digest/size from trusted attachment metadata; verify before atomic commit and report mismatch.

**Reported issue:** [#128](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/128) — [Python SDK][P2] Add attachment integrity contract for downloads. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A successful transport is not sufficient to establish content integrity for downloaded collaboration files.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/control_plane.py#L494-L508

**Required verification:**

- Return truncated or corrupted content and verify original destination is preserved and mismatch is typed.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `1a6f54e8372b94d55c4aac8f5410a89da896fe8b` on Debian 13 with Python 3.12.14, `python -m pytest -q --cov=json_api_forge` passed 747 tests with 4 skipped. Sync and async tests in tests/test_streaming_get.py cover excess and truncated bytes without relying on Content-Length. ForgeIntegrityError left the old destination intact. The installed wheel passed 732 tests each with HTTPX 0.28.0 and 0.29.0. [SDK build](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53260234289) and [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53260234243) passed.

## 22.0 DDM adapter type fidelity and conversion budgets

**Priority:** P1. **Ownership / inspect:** json_api_forge/integrations/ddm.py; json_api_forge/models.py; tests/test_python_library.py.

**Contract:** Optional DDM adapter preserves supported JSON root/key/value fidelity, bounded recursion and metadata; no full binary DDM guarantee.

**Dependencies:** 1, 5, 6, 9.

### 22.1 Keep DDM optional

**Implementation / acceptance:** Lazy import compatible YoungLion 0.1.x extra; missing extra produces ForgeIntegrationError with installation guidance; base client independent.

### 22.2 Define conversion domain

**Implementation / acceptance:** Mapping/list/tuple/scalar/null and supported DDM to_dict semantics; reject arbitrary executable object conversion beyond explicit interface.

### 22.3 Preserve JSON mapping keys

**Implementation / acceptance:** Require string keys or explicit collision-safe policy; no str coercion merging 1 and '1'; nested collisions rejected.

**Verification evidence:** 27614ffe93f686865bdb762e08301527ffb846f8 plus integrations/ddm.py and younglion.py. Linux x86_64, CPython 3.13.5. Eleven cases failed on baseline. `pytest -q --cov=json_api_forge --cov-report=json` passed 359, skipped 4. tests/test_ddm_conversion.py verifies nested non-string keys and integer/string collisions fail before sync/async HTTP dispatch. A separate YoungLion 0.1.2 MockTransport echo preserved a nested mapping, list, boolean and request ID. No binary conformance claim.

### 22.4 Bound recursive conversion

**Implementation / acceptance:** Track depth, item and byte ceilings and identity cycles, reject self/cyclic to_dict and unsupported values, no unbounded recursion.

**Verification evidence:** Same revision, environment and command as 22.3. tests/test_ddm_conversion.py passed boundary, active-path cycle, repeated reference, recursive adapter and invalid numeric/text fixtures. The byte limit covers UTF-8 names and values only. Third-party adapter internals and serialized request sizes remain outside this check.

### 22.5 Preserve response root fidelity

**Implementation / acceptance:** Object/array/scalar/null distinguishable; existing wrapper {'value':...} documented migration if changed, preserve metadata and errors. **Verification evidence:** At 63b476668ba67652951cd0d759fbaa8243db7e4d, 16 cases failed before adding DDMResponse in integrations/ddm.py. Linux CPython 3.12.14 with HTTPX 0.28.1 MockTransport passed 28 tests via `python -m pytest -q tests/test_ddm_conversion.py` and 16 separate sync/async JSON round trips with YoungLion 0.1.2. Hosted CI pending for #137.

### 22.6 Align with DDM core evolution

**Implementation / acceptance:** Versioned adapter compatibility and conformance fixtures for supported types only; DDM binary wire, UUID/GRADIENT and DB semantics not automatically supported by JSON API.

### 22.7 Qualify sync/async facades

**Implementation / acceptance:** DDMForgeClient/AsyncDDMForgeClient request/RPC and close ownership, same retry and credential rules as underlying client.

### 22.8 Bound recursive DDM conversion and detect cycles

**Implementation / acceptance:** Introduce cycle detection, depth and node budgets; return ForgeIntegrationError with a safe path instead of RecursionError.

**Reported issue:** [#135](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/135) — [Python SDK][P2] Bound recursive DDM conversion and detect cycles. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

_plain recursively traverses containers and to_dict results without a general visited-object or depth budget.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/integrations/ddm.py#L25-L36

**Required verification:**

- Test cyclic containers, mutually recursive adapters and valid nested objects.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 22.9 Prevent DDM mapping key coercion collisions

**Implementation / acceptance:** Require string keys or explicitly reject collisions before serialization; document supported conversion.

**Reported issue:** [#136](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/136) — [Python SDK][P2] Prevent DDM mapping key coercion collisions. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Converting all mapping keys with str(key) can merge distinct source keys and silently lose data.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/integrations/ddm.py#L25-L36

**Required verification:**

- Convert mapping with distinct keys sharing the same textual representation and verify deterministic rejection.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 22.10 Preserve DDM response root-type fidelity

**Implementation / acceptance:** Define a typed conversion envelope or documented reversible marker for non-object responses and preserve metadata.

**Reported issue:** [#137](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/137) — [Python SDK][P2] Preserve DDM response root-type fidelity. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Non-object responses are wrapped in a value field; the public adapter needs a reversible distinction between actual object and synthetic wrapper.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/integrations/ddm.py#L39-L46

**Required verification:**

- Round-trip scalar, list, null and actual object containing value without ambiguity.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

### 22.11 Record optional DDM extra

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** pyproject.toml declares optional YoungLion>=0.1.0,<0.2; integration imports lazily.

## 23.0 YoungLion integration and optional ecosystem

**Priority:** P1. **Ownership / inspect:** json_api_forge/integrations/younglion.py; json_api_forge/integrations/__init__.py; PYTHON_LIBRARY.md.

**Contract:** YoungLion facade remains optional and shares base conversion/transport policy, sync/async parity and explicit supported extras.

**Dependencies:** 1, 9, 22.

### 23.1 Preserve YoungLion facade contract

**Implementation / acceptance:** Current sync YoungLionForgeClient wraps DDM facade and CRUD/connection helpers, base transport remains single owner.

### 23.2 Add parity without duplicated semantics

**Implementation / acceptance:** Async facade shares conversion/path/validation and metadata, no hidden blocking call, context manager closes owned client. **Verification evidence:** On Linux CPython 3.12.14, HTTPX 0.28.1 MockTransport, the async import failed at 2a9fe68782fc7eb379290aab17de1cd9a5e0cd95. After adding AsyncYoungLionForgeClient in integrations/younglion.py, `python -m pytest -q tests/test_ddm_conversion.py` passed 30 cases including CRUD, error, metadata and cancellation parity. A separate YoungLion 0.1.2 async create echo passed. Live server and hosted CI pending for #138.

### 23.3 Qualify extras dependency boundaries

**Implementation / acceptance:** YoungLion>=0.1.0,<0.2 documented current range, no required DDM import in base, tested missing/unsupported optional dependency.

### 23.4 Define future integration contract

**Implementation / acceptance:** DDM and other YoungLion packages via explicit typed adapters and conformance vectors; no cross-product source tree merge or mandatory service.

### 23.5 Keep examples secret-safe

**Implementation / acceptance:** Env-derived API keys and synthetic local endpoints, no real credentials or production account data.

### 23.6 Document supported conversion limitations

**Implementation / acceptance:** No claim arbitrary DDM values losslessly map to JSON, preserve exact request/response error and metadata policy.

### 23.7 Provide async YoungLion facade parity

**Implementation / acceptance:** Provide async YoungLion facade with matching CRUD and lifecycle behavior, delegating to shared validation.

**Reported issue:** [#138](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/138) — [Python SDK][P2] Provide async YoungLion facade parity. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

YoungLionForgeClient exposes only synchronous convenience methods, leading async users to implement their own routing and conversion.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/json_api_forge/integrations/younglion.py#L9-L43

**Required verification:**

- Run equivalent sync/async CRUD requests and verify matching paths, bodies, errors and resource ownership.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

Static review: confirm behavior before implementation. Priority is an engineering impact estimate, not CVSS.

## 24.0 Performance bounded memory and adaptive resource strategy

**Priority:** P1. **Ownership / inspect:** json_api_forge/client.py; json_api_forge/pagination.py; json_api_forge/enterprise.py; json_api_forge/_io.py.

**Contract:** Measured resource strategy separates network, file/CPU work, scheduling and lazy response use; no mandatory new service or GPU.

**Dependencies:** All runtime groups.

### 24.1 Measure real workload envelope

**Implementation / acceptance:** Exact SHA, Python/HTTPX/OS, response sizes/page count/endpoints/latency, CPU/RSS and event-loop delay, error/timeout rate.

### 24.2 Separate network I/O from CPU/file work

**Implementation / acceptance:** Async transport and bounded owned thread offload for blocking filesystem; do not offload blindly or block loop.

### 24.3 Lazy fetch and unload response resources

**Implementation / acceptance:** On-demand iteration and optional import, close consumed response/body and unused endpoint on defined lifecycle; no loss of durable data.

### 24.4 Bound global scheduling

**Implementation / acceptance:** Per-client connection pool, aggregate cluster queue/concurrency/deadline, body/response/diagnostic and attachment budgets.

### 24.5 Choose automatic strategy by measured workload

**Implementation / acceptance:** Offloading/Unloading/Lazy/combined where safe, explicit limits and deterministic fallback; no inference/GPU dependency.

### 24.6 Benchmark sync vs async and bulk

**Implementation / acceptance:** Real local controlled HTTP fixture, matched limits, report p50/p95/p99, peak RSS, cancellation and partial results; no fabricated speedup.

### 24.7 Keep dependency footprint minimal

**Implementation / acceptance:** HTTPX required, optional YoungLion extras lazy, standard library first; no mandatory framework/DB/server or new dependency without benefit.

## 25.0 Security privacy and failure injection

**Priority:** P0. **Ownership / inspect:** SECURITY.md; json_api_forge/client.py; json_api_forge/control_plane.py; json_api_forge/errors.py; tests/test_v051_security.py.

**Contract:** Security and fault injection apply to endpoint, credentials, parser, file and observer surfaces; actual server authorization and TLS unchanged.

**Dependencies:** All groups, P0 throughout.

### 25.1 Maintain trust model

**Implementation / acceptance:** Untrusted server JSON/headers, user URLs/paths/files and optional callbacks; trusted configured endpoint and credentials, no replacement of server auth.

### 25.2 Redact sensitive data consistently

**Implementation / acceptance:** Headers/tokens/userinfo/query, passwords/session/tickets, payload and private path in errors/observer/repr/logs; synthetic examples only.

### 25.3 Test malicious/malformed inputs defensively

**Implementation / acceptance:** Traversal, duplicate JSON, nonfinite values, oversized body, redirects/TLS and file identity fixtures; no real unauthorized endpoint traffic.

### 25.4 Fault-inject lifecycle failures

**Implementation / acceptance:** Cancel during stream/read/write/close/login/bulk, partial cluster init, disk failure and uncertain mutation, owned cleanup and correct typed error.

### 25.5 Keep transport verification strict

**Implementation / acceptance:** No automatic downgrade or disabled TLS, explicit approved CA/proxy and endpoint context; no ambient credential sharing.

### 25.6 Review dependencies and AI provenance

**Implementation / acceptance:** Pinned Actions, supported HTTPX bounds and vulnerability review; CLA, material AI disclosure and human review per policy.

## 26.0 Typing documentation compatibility and installed package

**Priority:** P0. **Ownership / inspect:** json_api_forge/__init__.py; json_api_forge/models.py; json_api_forge/py.typed; pyproject.toml; tests; PYTHON_LIBRARY.md.

**Contract:** Installed typing, documentation and dependency compatibility remain explicit public API contract across Python/HTTPX versions.

**Dependencies:** 1, 2, 6, 9, 16, 22–23.

### 26.1 Maintain public type surface

**Implementation / acceptance:** Generic ForgeResponse, JsonObject, typed options/errors and context managers, stable exported API and meaningful annotations.

### 26.2 Validate minimum and maximum dependencies

**Implementation / acceptance:** Test actual lowest supported HTTPX and latest within approved bound, sync/async lifecycle and platform differences; no dependency bump without review.

### 26.3 Check installed wheel outside checkout

**Implementation / acceptance:** Import all public exports, py.typed, metadata and examples in isolated environment; no source-tree import leakage.

**Verification evidence:** 9814c6692256addfd700bd7d316edad63ebaa8aa distributions, Debian 13 x86_64 CPython 3.13.5. Copied contract-tests/installed_sdk.py to a temporary directory outside the repository. Separate clean environments for wheel and sdist passed `python -I installed_sdk.py base`, `python -I -m mypy --strict --no-incremental installed_sdk.py`, then installation of the same artifact with [ddm], `pip check` and `python -I installed_sdk.py ddm`. All declared exports, installed location, metadata, py.typed, generic sync/async health and optional DDM response checks passed (mypy 1.20.2, HTTPX 0.29.0, YoungLion 0.1.2). Mock requests only. Other platforms and hosted CI pending.

### 26.4 Verify documentation examples

**Implementation / acceptance:** Sync/async, pagination/batch/cluster/control plane and optional integration snippets parse/run in synthetic environment, env secrets only.

### 26.5 Maintain compatibility matrix

**Implementation / acceptance:** Python/HTTPX/server/component versions and supported feature gates, unknown combinations fail clearly; no claim untested versions.

### 26.6 Keep package metadata truthful

**Implementation / acceptance:** Name/version/license and docs, pure Python wheel tag, extras and dependencies; LICENSE-METADATA.json currently product_version 0.5.1 vs 0.5.2 package, track correction under owner review.

### 26.7 Validate minimum and maximum supported HTTPX versions

**Implementation / acceptance:** Add CI jobs testing minimum and newest allowed HTTPX releases, including real socket and cancellation cases.

**Reported issue:** [#139](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/139) — [Python SDK][P2] Validate minimum and maximum supported HTTPX versions. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

SDK permits a broad HTTPX range but uses custom stream ownership and transport behavior; compatibility must be proven across supported dependency boundaries.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/pyproject.toml

**Required verification:**

- Install clean environments at dependency boundaries and run transport, protocol and cluster contract suites.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At `e0122e145304500180ad18bd1f9e1ae39d9e377b` on Linux CPython 3.12.14, `uv build --wheel` followed by isolated wheel installation and `python -I -m pytest -q tests --ignore=tests/test_manifest_security.py --ignore=tests/test_roadmap_refs.py` passed 629 tests each on HTTPX 0.28.0 and 0.29.0 outside the source tree. This included socket cancellation, protocol and cluster tests. The two exclusions require repository files and passed in the source suite. [Both boundary jobs passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182650311) in `.github/workflows/python-library.yml`. The newest compatible version can change.

### 26.8 Add installed-wheel public typing and import contract gate

**Implementation / acceptance:** Test installed wheel and sdist in isolated environments with mypy or pyright and optional extras matrix.

**Reported issue:** [#140](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/140) — [Python SDK][P2] Add installed-wheel public typing and import contract gate. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

The package declares py.typed; source-tree tests alone do not guarantee installed wheel exports and annotations work for downstream users.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/python-library/pyproject.toml

**Required verification:**

- Verify public imports, generic response types and optional DDM behavior from built artifacts, not source checkout.
- Cover sync/async parity where applicable and document compatibility implications.
- Add focused regression tests and pass SDK CI; keep the PR independently reviewable.

**Verification evidence:** At 8de528b223a90eabf55a2936f51b57279529da46, the [Python 3.13 distribution job](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53179801377/job/164681312274) passed both independent builds and the installed wheel and sdist step. In a separate environment for each artifact, contract-tests/installed_sdk.py verified exports, py.typed, package identity and sync/async response types. Strict mypy passed. The base install omitted YoungLion and both DDM adapters converted the mock response after installing the extra.

## 27.0 Server contract tests cross-platform CI and coverage

**Priority:** P0. **Ownership / inspect:** contract-tests/test_against_main.py; .github/workflows/python-library.yml; .github/workflows/codeql.yml; scripts/check_critical_coverage.py; tests.

**Contract:** Separate pinned main contract, OS matrix, distro install and coverage distinguish current failed/cancelled workflow from historical passes.

**Dependencies:** All affected groups; gates 28.

### 27.1 Keep pinned main integration separate

**Implementation / acceptance:** Reviewed server c1fa3cd6aaa6010fa49301638463dbfc789deac2 checkout, disposable local fixture, no server tree merged into SDK.

### 27.2 Expand real contract coverage

**Implementation / acceptance:** CRUD/RPC/idempotency/pagination/batch, control-plane auth/documents/collaboration and failures; old/new supported server version matrix.

### 27.3 Maintain Python 3.10–3.14 matrix

**Implementation / acceptance:** Linux x64/ARM64, Windows x64/ARM64, macOS Intel/Apple Silicon actual configured lanes, report skips/cancel separately.

**Verification evidence:** Partial on 9814c6692256addfd700bd7d316edad63ebaa8aa, Linux x86_64. `python -m pytest -q tests` with HTTPX 0.29.0 passed 347 and skipped 4 per interpreter (CPython 3.10.22, 3.11.18, 3.12.14, 3.13.5, 3.14.10). CPython 3.12.14 with HTTPX 0.28.1 passed 141 retry, bulk and lifecycle tests against the installed wheel. macOS, Windows and ARM64 not tested locally.

### 27.4 Resolve current SDK workflow gap

**Implementation / acceptance:** Build #22 Apple Silicon Python 3.14 cancelled and reproducible distribution job skipped; inspect job cause before claiming release-ready, other jobs succeeded.

### 27.5 Qualify distro PEP 517 install

**Implementation / acceptance:** Debian/Arch/Fedora/Rocky9/cPanel family/openSUSE/Alpine musl, clean build and import outside checkout; no binary dependence claim from one OS.

### 27.6 Maintain critical branch coverage

**Implementation / acceptance:** Focused sync/async tests, coverage thresholds and security regression, no weakening tests/thresholds to green run.

### 27.7 Verify branch ownership manifest and CodeQL

**Implementation / acceptance:** No main/editor/examples source trees, immutable actions, hash manifest and source/installed checks; CodeQL #165 historical success.

### 27.8 Record historical workflow outcomes

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** SDK #22 overall failed/cancelled packaging; CodeQL #165 and contract/coverage jobs successful at audit SHA.

## 28.0 Reproducible package artifacts license and suite release

**Priority:** P0. **Ownership / inspect:** pyproject.toml; VERSION; LICENSE-METADATA.json; RELEASE.md; RELEASE_ASSETS.md; RELEASE_CHECKLIST.md; .github/workflows/python-library.yml.

**Contract:** Reproducible artifacts, exact source, license and authorized component release are distinct from CI build; no automatic PyPI/GitHub publication.

**Dependencies:** 26, 27.

### 28.1 Record existing release baseline

**Implementation / acceptance:** python-library-v0.5.2 prerelease published 2026-11-14; package version 0.5.2; no new release permission.

### 28.2 Qualify reproducible distributions

**Implementation / acceptance:** Two wheels byte-identical and sdist payload comparison, py3-none-any, twine check, metadata and source bundle/checksums; current job skipped.

**Verification evidence:** Partial on 9814c6692256addfd700bd7d316edad63ebaa8aa. Linux x86_64 CPython 3.13.5, SOURCE_DATE_EPOCH from git, two `python -m build --installer uv` runs from a clean archive. Wheel cmp, sdist payload and metadata checks from python-library.yml and twine check passed. Local py3-none-any wheel SHA-256 was 148f254827edb7d1d72e38d581b2d02888ada0f391ea64f65355531604c48ec0. This does not verify a release bundle or hosted packaging job.

### 28.3 Validate artifact provenance

**Implementation / acceptance:** Exact SDK SHA/run, verified file inventory/digests and installed wheel smoke, coordinated main component manifest and reviewed server compatibility.

### 28.4 Preserve actual license terms

**Implementation / acceptance:** LicenseRef-JAF-SASH-1.1 source available, not OSI, third-party licenses separate; previous Apache suggestion is not adopted license.

### 28.5 Review license metadata mismatch

**Implementation / acceptance:** Current LICENSE-METADATA.json product_version 0.5.1 while VERSION/pyproject 0.5.2; validate authoritative owner metadata and correct separately without relicensing.

### 28.6 Keep publication manual and authorized

**Implementation / acceptance:** Workflow contents:read, no PyPI release or GitHub tag/publication from docs; owner approves version and external credentials.

### 28.7 Coordinate GitHub-first distribution

**Implementation / acceptance:** PR #211 on main pending review; no R2 removal until verified Worker digest/legacy URL/signed repository, package release independent.

### 28.8 Record published component and license

**Implementation / acceptance:** Keep narrow documentary or historical fact distinct from runtime qualification.

**Baseline evidence only:** python-library-v0.5.2 prerelease exists; LicenseRef-JAF-SASH-1.1 current metadata; no new qualification.

## 29.0 Long-term SDK direction and governance

**Priority:** P2. **Ownership / inspect:** AGENTS.md; ARCHITECTURE.md; ROADMAP.md; PYTHON_LIBRARY.md; GOVERNANCE.md; AI_USAGE_POLICY.md.

**Contract:** Future typed client/enterprise/DDM directions preserve source ownership, explicit compatibility and evidence; owner controls version and publication.

**Dependencies:** All groups.

### 29.1 Maintain stable numbered requirements

**Implementation / acceptance:** Read preamble, smallest leaf, dependencies and source; exact links, parent state, issue mapping and evidence; governance P0.

### 29.2 Define compatible future client generation

**Implementation / acceptance:** Canonical main schema/OpenAPI and typed models, deterministic codegen, explicit API version, no unsupported endpoint advertised.

### 29.3 Evaluate advanced streaming and transport adapters

**Implementation / acceptance:** Bounded bytes/cancellation and compatible HTTPX transport contract, optional features only after trust and lifetime gates.

### 29.4 Evaluate enterprise features safely

**Implementation / acceptance:** Circuit/failover and retry semantics first, observability and shared domain/consistency contracts before distributed mutation automation.

### 29.5 Expand optional DDM integration carefully

**Implementation / acceptance:** Conformance with supported YoungLion/DDM versions and root type fidelity, no forced dependency or binary protocol assumption.

### 29.6 Define v1 acceptance without release promise

**Implementation / acceptance:** Sync/async parity, stable typed API, real server rolling compatibility, reproducible installed packages and license review.

### 29.7 Record human and AI review

**Implementation / acceptance:** Exact SHA/environment/command/outcome, material GPT-6.2 assistance, CLA and human maintainer decision; no automatic issue/PR closure or publication.
