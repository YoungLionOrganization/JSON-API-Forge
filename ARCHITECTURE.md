# JSON API Forge — Server / main architecture

Audit revision: `48d4d3307e4a3fce4e0678657f830c45d16b24ac` (2026-12-14 Asia/Baku). [CI #121](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49031687359) failed Python 3.13 security/dependency audit; [server builds #94](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49031687267) and [CodeQL #175](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49031687241) succeeded. v0.5.2 published 2026-11-14. No new release authorization.

## Shared preamble

This is the living engineering contract for `main`, not a claim all features exist. Read [AGENTS.md](AGENTS.md), this preamble and only the selected numbered leaf, parent, dependencies and source at the same revision. [BRANCHES.md](BRANCHES.md) defines component ownership. Root [ROADMAP.md](ROADMAP.md) is the execution ledger; detailed operational references remain in `docs/`.

### System boundary

- Python >=3.10, FastAPI/ASGI, Pydantic, SQLAlchemy async, configured SQL/Mongo, Redis/local cache, HTTPX, optional WSGI adapter. Canonical runtime/CLI/schemas/TypeScript on main, no Editor/Python SDK/examples source trees.
- Declarative manifest/fragments → typed validated config → per-project runtime services → project route assembly → FastAPI factory/transport. Internal metadata separate from business resources; SQL idempotency ledger in the same business transaction as protected effects.
- Trust: untrusted HTTP/files/remote responses, reviewed operator config and trusted Python hooks; per-project authorization, scoped credential domains, bounded I/O and safe failure. JSON is not a general-purpose execution language.
- Editor control plane explicitly enabled, separate auth and capabilities; Editor and Python SDK independently consume versioned server contracts. User data, secret values, production actions and release authority stay outside documentation.

```mermaid
flowchart TD
  CONFIG[Manifest / fragments / schema] --> VALID[Typed validation / merge]
  VALID --> RUNTIME[Project runtime / generation]
  RUNTIME --> ROUTES[Route assembly]
  ROUTES --> FACTORY[FastAPI / middleware / control plane]
  FACTORY --> AUTH[Auth / tenant / budgets]
  AUTH --> SQL[Business SQL / same-tx idempotency]
  AUTH --> MONGO[Mongo / declared resources]
  AUTH --> EXT[Named ops / hooks / outbound HTTP]
  RUNTIME --> CACHE[Cache / limits / events / media]
  FACTORY --> META[Internal metadata / Editor identity / audit]
  CLIENT[Editor / Python SDK / TS] --> FACTORY
```

### Evidence and execution policy

- P0 integrity/security/compatibility; P1 performance and feature maturity; P2 future primitives not commitments. Stable IDs retain previous 1.1/1.2, 2.1/2.2, 3.1/3.2. All 42 currently open Main issues mapped; old reports require reproduction at current revision.
- Gate order: 1–4, 10–15, 20–21, 29 safety in parallel; 5–9 data; 16–19 and 22–24 dependent services; 25–28 and 30–31 operational/contract/release; 32 governance throughout. See roadmap dependencies; P0 always overrides optional expansion.
- Evidence is exact SHA, fixture, environment, command, expected/actual, remaining limitation. Source facts, unit/mock, real dependency, browser, platform install, production and release evidence distinct. No unchecked feature claimed complete; no issue/PR closed or merged by mapping.
- Preserve SASH 1.1 and actual third-party terms, CLA, human review and material AI disclosure. No new version/tag/release/registry upload or production mutation. All changes include MANIFEST.sha256.

Primary references: [source architecture](docs/01-Architecture.md), [config](docs/02-Configuration-Reference.md), [security](docs/25-Security-Threat-Model.md), [transaction contract](docs/17-Transactions-Idempotency-and-Consistency.md), [Editor control plane](docs/42-Editor-Control-Plane.md), [reload](docs/44-Development-Reload-and-App-Isolation.md), [non-goals](docs/41-Known-Limits-and-Non-Goals.md), [release checklist](RELEASE_CHECKLIST.md), [AI policy](AI_USAGE_POLICY.md).


## 1.0 Configuration and route resolution

**Priority:** P0. **Ownership / inspect:** framework/config.py; framework/settings.py; framework/validation.py; framework/schema.py; framework/routers/project.py; schemas; docs/02-Configuration-Reference.md; docs/36-Configuration-Merge-Semantics.md.

**Contract:** Configuration compiler is the sole gate to route assembly: typed manifest, ordered fragments, path and prefix identity, canonical schema and validation before any live swap.

**Dependencies:** None; feeds 2, 4, 5–11 and 20.

### 1.1 Resolve overlapping prefixes

**Implementation / acceptance:** Longest normalized matching project prefix, segment boundary and reserved management paths; test /a, /a/b, /ab, root and unknown paths without cross-tenant dispatch. **Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_project_prefixes.py` passed as part of a 50-test selection. `framework/config.py` and `framework/runtime.py` — Both lookup orders chose the longest whole segment for /a, /a/b and /ab. Root, management and unknown paths selected no tenant. Strict loading rejected conflicts and resilient loading isolated both owners while keeping /ab. The nested lookup case uses a programmatic configuration. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

### 1.2 Reject invalid config before route availability

**Implementation / acceptance:** Typed models, strict unknown fields, complete schema/semantic validation and useful JSON path diagnostics; failed candidate cannot replace live route table. **Verification evidence:** Partial at `e9d66aade085c4df3beaf1d70a8a9478132b0056`. On Linux CPython 3.12.14, `python -m pytest -q --cov=framework` passed 499 tests with 18 skipped. Eight tests failed before adding Draft 2020-12 metaschema checks in `framework/config.py`. The seven field cases in `tests/test_declared_schemas.py` now reject bad nested keywords after merging and report the path without the value. In `tests/test_v051_reload.py`, a failed edit preserved the previous route, excluded the replacement and allowed a separate project to update. Correcting the schema activated the replacement. Generated schemas matched. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555). Reference resolution and complete semantic coverage remain open.

### 1.3 Define manifest and fragment ownership

**Implementation / acceptance:** Discover only supported app manifests and ordered config fragments under app/<AppName>; deterministic sorted merge, disabled apps and ignored data/media paths.

### 1.4 Validate merge rules and conflict semantics

**Implementation / acceptance:** Explicit array replacement/merge rules, duplicate declarations and type changes; preserve deterministic results under reordered filesystem enumeration.

### 1.5 Bound configuration ingestion

**Implementation / acceptance:** Preserve 2 MiB file and 256 fragments per app documented limits; validate aggregate bytes, object depth/count, symlink/canonical path and finite values before parse/merge; test regression at exact limits.

**Verification evidence:** Partial for 1.4–1.5 on 5f92c395a5b79a5e866b348c111714e3fd79e013 plus framework/config.py changes. Linux x86_64, CPython 3.13.5, temporary projects in tests/test_config_input_budgets.py. `pytest -q tests/test_config*.py` passed 23 tests after eight new cases failed on baseline. The parser rejected duplicate decoded members and nonfinite numbers before merge, preserved overrides across fragments and isolated the invalid project. Separate object-count limits and full boundary qualification remain open.

### 1.6 Validate names and route collisions

**Implementation / acceptance:** Normalized slug/prefix, case/Unicode filesystem collision and reserved route detection; reject conflicting app/graph/hook paths before startup.

### 1.7 Keep JSON declarative

**Implementation / acceptance:** Only bounded typed primitives, no eval or arbitrary expression interpreter; complex domain logic named SQL/RPC or reviewed Python hooks.

### 1.8 Maintain generated schemas

**Implementation / acceptance:** Pydantic and exported manifest/fragment/project/graph schemas match; forge schema idempotent, checked-in schema diff and IDE fixtures; no unsupported enum accepted prematurely.

### 1.9 Version and migrate configuration

**Implementation / acceptance:** Document v0.2-v0.5 migration, explicit deprecated keys and forward incompatibility; doctor reports actionable change, never rewrite user configs silently.

### 1.10 Provide configuration provenance for merged values

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#72](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/72) — [Main][P2] Provide configuration provenance for merged values. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Deep merges make production configuration mistakes difficult to diagnose when multiple fragments contribute conflicting values.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/config.py#L98-L115

**Required verification:**

- Verify source attribution for nested merges, arrays and environment values without revealing secrets.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 1.11 Document current config limits

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** docs/44-Development-Reload-and-App-Isolation.md documents 2 MiB/file and 256 fragments/app; source/runtime limit tests remain pending.

## 2.0 Runtime ownership and startup rollback

**Priority:** P0. **Ownership / inspect:** framework/runtime.py; framework/factory.py; framework/db.py; framework/mongo.py; framework/cache.py; tests/test_db_registry_rollback.py; tests/test_night_resilience.py.

**Contract:** Factory owns process resources and runtime owns project services. Every successful allocation has an owner and a reverse-order, cancellation-safe disposal path.

**Dependencies:** 1; feeds 4, 5, 8, 13, 16–18.

### 2.1 Account for each allocated service

**Implementation / acceptance:** Start/close synthetic project; registry, pool, cache, event hub, datasource and media owners closed exactly once, including async cleanup.

### 2.2 Rollback second-service failure

**Implementation / acceptance:** Inject failure opening second dependency, preserve original error and close first service despite cancellation or cleanup error. **Verification evidence:** At 6ad05d7 with tests/test_runtime_start_cancellation.py on Linux Python 3.10.22, both test_second_backend_failure_survives_cleanup_error cases passed. framework/runtime.py preserved the original Mongo selection error and attempted SQL disposal exactly once despite OSError or driver cancellation. Failed disposal does not prove external resources were released.

### 2.3 Separate process and project resources

**Implementation / acceptance:** Factory owns middleware/internal metadata/lifespan; runtime owns project-specific services and routing references; no global singleton leaking business data.

### 2.4 Guard startup cancellation

**Implementation / acceptance:** Track partial ownership before awaited init; cancellation cleanup shielded only within bounded deadline, then re-raise original cancellation. **Verification evidence:** Linux Python 3.13, b57a7a5 + runtime patch adapted from 30f1022 (PR #204). Four regressions failed before, passed after in tests/test_runtime_start_cancellation.py. SQL and Mongo startup cancellation releases owned services once and preserves borrowed leases under repeated cancellation. framework/runtime.py applies a cooperative 10 s timeout per service, not a process-wide deadline. Full shutdown and live driver checks remain under 2.6 and 8.4.

### 2.5 Define capability readiness

**Implementation / acceptance:** Dependency required/optional status, project-specific readiness, graceful degradation only when explicitly configured; process liveness not DB availability.

### 2.6 Bound shutdown and disposal

**Implementation / acceptance:** Stop admission, drain active requests/tasks, close in reverse order with deadline, preserve diagnostics and no unbounded orphan workers.

### 2.7 Qualify WSGI/ASGI behavior

**Implementation / acceptance:** Native ASGI preferred for realtime; Passenger/a2wsgi limitations explicit, no claim of WebSocket support in incompatible deployment.

### 2.8 Isolate project startup failure from cancellation cleanup

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#67](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/67) — [Main][P2] Isolate project startup failure from cancellation cleanup. Issue priority [P2]; reproduce against current revision before implementation. **Verification evidence:** [CI 49630085090](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49630085090) passed on 6ad05d7 after 0d4c075 and d76a3a2. The runtime and Mongo rollback tests cover synthetic startup cancellation. Rechecked #204 against 328bd59328760d4ad3406bebd6f4705dd8a8aaa1 on Linux CPython 3.12.14. Running pytest on tests/test_runtime_start_cancellation.py, tests/test_mongo_rollback.py, tests/test_db_registry_rollback.py and tests/test_shared_table*.py passed all 29 cases. Cancellation at both SQL and Mongo awaits releases owned services exactly once and leaves borrowed leases alive. Live backend faults remain under 30.2.

**Reported context / source:**

Runtime startup and teardown own several backend resources; partial initialization must remain cancellation-safe.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/runtime.py#L67-L150

**Required verification:**

- Cancel startup at each backend boundary and assert engines, caches and hubs close exactly once.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 2.9 Document service ownership

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** docs/01-Architecture.md defines factory/runtime ownership and SQL/Mongo/cache cleanup direction; not a runtime pass.

## 3.0 Write consistency and idempotency

**Priority:** P0. **Ownership / inspect:** framework/operations.py; framework/db.py; framework/crud.py; framework/api_models.py; docs/17-Transactions-Idempotency-and-Consistency.md; tests/test_idempotency_json_types.py.

**Contract:** Protected SQL mutation and replay ledger share one transaction; replay eligibility is explicit per operation, not inferred from HTTP method or request ID.

**Dependencies:** 5, 7, 9, 10, 11; required by 26.

### 3.1 Repeat protected operation once

**Implementation / acceptance:** Same scope/key/request fingerprint returns same committed response; concurrent duplicate protected SQL write results in one effect.

### 3.2 Rollback before commit

**Implementation / acceptance:** Inject transaction failure before effect/ledger commit; no false success or replay ledger state; subsequent retry safe per contract.

### 3.3 Keep ledger in business transaction

**Implementation / acceptance:** No split internal metadata ledger for protected SQL side effects; route, tenant, principal and canonical request identity checked.

### 3.4 Reject mismatched key reuse

**Implementation / acceptance:** Same key/different body or operation conflicts with stable error; distinguish JSON null, numbers, booleans and nonfinite values.

### 3.5 Document replay eligibility per operation

**Implementation / acceptance:** GET safety and explicitly deduplicated SQL mutations separate from arbitrary PUT/DELETE/hooks, HTTP/Mongo/media/external effects; request ID alone not idempotency.

### 3.6 Define batch atomicity

**Implementation / acceptance:** Bound row count/bytes and validate all entries before transaction; 1..configured max, all-or-nothing SQL batch; no automatic retry where ledger absent.

### 3.7 Define uncertainty after lost response

**Implementation / acceptance:** Reconcile committed outcome by application identity or supported ledger; no claim cancellation rolls back already committed effects.

### 3.8 Design durable outbox recipes

**Implementation / acceptance:** Future broker/outbox only with transaction boundary, stable event ID, retry/deduplication and explicit at-least-once contract; current in-process hub not durable.

### 3.9 Document same-transaction ledger

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** docs/17-Transactions-Idempotency-and-Consistency.md and docs/01-Architecture.md establish the SQL ledger contract; not all operations covered.

## 4.0 Application generations and live reload

**Priority:** P0. **Ownership / inspect:** framework/reload.py; framework/factory.py; framework/runtime.py; docs/44-Development-Reload-and-App-Isolation.md; tests/test_v051_reload.py.

**Contract:** Live reload replaces validated generations atomically while preserving unchanged projects; active responses lease retired runtime until bounded drain.

**Dependencies:** 1, 2; interacts with 10–13, 17, 24.

### 4.1 Document current live app boundary

**Implementation / acceptance:** Source entrypoints use create_live_app; embedded create_app fixed snapshot; JSON watcher separate from Python-hook restart; preserve no listener restart.

### 4.2 Build candidate before atomic switch

**Implementation / acceptance:** Validate config, initialize replacement services and route table before swap; unchanged apps retain resources; failed app cannot poison healthy siblings.

### 4.3 Track requests by generation

**Implementation / acceptance:** Lease/refcount active generation through response body/stream close; old route table remains usable until lease drain.

### 4.4 Separate reload triggers

**Implementation / acceptance:** JSON manifest/fragments and root .env as documented; process-wide settings/hooks restart; ignore mutable data/media; debounce atomic writes.

### 4.5 Qualify add disable remove and rollback

**Implementation / acceptance:** Two-app fixture, edit invalid JSON, repair, disable/remove/re-add, concurrent request and no cross-app route/cache reuse.

### 4.6 Keep reload resource use bounded

**Implementation / acceptance:** Only changed projects rebuilt, stable fingerprints, deduplicated notifications, bounded pending generation count and explicit shutdown.

### 4.7 Reload transient failures need bounded retry

**Implementation / acceptance:** Distinguish permanent validation failures from transient dependencies; retry with backoff, cap retries and expose last attempt.

**Reported issue:** [#39](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/39) — [Main][P2] Reload transient failures need bounded retry. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

reload_now marks a failed signature observed; a transient startup outage can leave a corrected configuration unapplied indefinitely.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/reload.py#L117-L187

**Required verification:**

- Simulate unavailable DB recovering without another file change; verify old generation remains active until successful swap.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_v051_reload.py` passed as part of a 50-test selection. `framework/reload.py` and `docs/44-Development-Reload-and-App-Isolation.md` — An injected connection refusal kept the prior runtime available. The watcher applied the new configuration without another edit and cleared the error. Fake time verified the last attempt and three retries with 1, 2 and 4 second delays. No external outage was induced. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

### 4.8 Bound retired-generation drain time

**Implementation / acceptance:** Introduce an explicit drain deadline, cooperative stream termination and drain metrics without interrupting ordinary in-flight requests.

**Reported issue:** [#40](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/40) — [Main][P2] Bound retired-generation drain time. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Long-lived requests can fill the two retired-generation slots and prevent future reloads.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/reload.py#L106-L130

**Required verification:**

- Hold two streaming generations open, request a third reload and verify bounded documented behavior.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_v051_reload.py` passed as part of a 50-test selection. `framework/reload.py` and `docs/44-Development-Reload-and-App-Isolation.md` — The third swap waited for slots held by HTTP and WebSocket streams. Both cleaned up against live services after a 0.1 s test grace and the next attempt succeeded. Ordinary requests finished during shutdown. The reload_drain metric times cooperative cleanup, which has no hard limit for code that ignores cancellation. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

### 4.9 Recover from retired-generation disposal errors

**Implementation / acceptance:** Isolate disposal failures, report them and allow clean generations to continue.

**Reported issue:** [#41](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/41) — [Main][P2] Recover from retired-generation disposal errors. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

task.result() is evaluated before the candidate exception handler; teardown failure can interrupt subsequent reload processing.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/reload.py#L117-L130

**Required verification:**

- Inject an exception from retired close; assert watcher survives and next valid config applies.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_v051_reload.py` passed as part of a 50-test selection. `framework/reload.py` and `docs/44-Development-Reload-and-App-Isolation.md` — An injected retired close failure logged its exception type without its message. The watcher stayed alive and served value 3 after the next edit. Recovery does not establish that an external driver released resources after a failed close. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

### 4.10 Coordinate configuration generations across workers

**Implementation / acceptance:** Add an optional shared generation/ack protocol and readiness signal for inconsistent workers.

**Reported issue:** [#42](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/42) — [Main][P2] Coordinate configuration generations across workers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Process-local reload state cannot guarantee all workers serve the same configuration generation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/reload.py

**Required verification:**

- Run two workers with staggered reload; verify generation divergence is observable and reconciled.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

This is a static-review finding; reproduce and confirm scope before changing behavior. Do not treat the priority as a verified CVSS rating.

## 5.0 SQL engine registry and pool lifecycle

**Priority:** P0. **Ownership / inspect:** framework/db.py; framework/runtime.py; framework/settings.py; docs/04-Databases.md; tests/test_db_registry_rollback.py; tests/test_v04_crud_db_helpers.py.

**Contract:** SQL registry owns configured async engines/pools and reflection; aliases, shared tables and driver behavior are explicit and validated before serving.

**Dependencies:** 1, 2, 6; feeds 3, 7, 9, 20.

### 5.1 Validate database alias ownership

**Implementation / acceptance:** Per-project alias/config and connection pooling; deliberate shared DSN/table contracts, no accidental tenant database switch.

### 5.2 Preserve transactional registry startup

**Implementation / acceptance:** Open and reflect all required engines under rollback ownership; cancellation after first allocation closes all created engines.

### 5.3 Qualify SQLite PostgreSQL and MySQL

**Implementation / acceptance:** Dialect-specific SQLAlchemy async drivers and schema behavior; explicit capability matrix, no portability promise from SQLite tests.

### 5.4 Bound pool and operation lifetime

**Implementation / acceptance:** Pool size/overflow/wait and connection/statement deadline; return connection on success/error/cancel, no blocking GUI or event loop.

### 5.5 Keep credentials secret

**Implementation / acceptance:** Resolve approved environment config, redact DSN and database exceptions in logs; no plaintext in public metadata.

### 5.6 Validate identifiers and parameter binding

**Implementation / acceptance:** Identifiers from validated config/reflection, bind values, reject untrusted arbitrary SQL identifiers and query fragments.

### 5.7 Validate reflected primary key and cursor semantics

**Implementation / acceptance:** Validate actual key uniqueness, cursor determinism and compatible types; fail startup with actionable errors.

**Reported issue:** [#44](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/44) — [Main][P1] Validate reflected primary key and cursor semantics. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Contract checks verify column names, not uniqueness or nullability of configured identity and cursor columns.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/db.py#L98-L132

**Required verification:**

- Use nonunique, nullable and incompatible reflected columns; assert rejection or documented supported composite ordering.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

This is a static-review finding; reproduce and confirm scope before changing behavior. Do not treat the priority as a verified CVSS rating.

**Verification evidence:** Initial checks on 9154584f8c562c5ab8326c17b382037a312fdc6b plus framework/db.py. Linux CPython 3.12.14, temporary SQLite files in tests/test_reflected_identity.py. Ten invalid identity/cursor cases accepted before the fix now fail startup. Three valid identities pass. Targeted registry, v04, v052 and roadmap tests passed (103). For auto_create see 6.2. [Main CI 49395739408](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49395739408) passed at 168f1c03590e4872690b69bb1fbfad449fd0817a with Python 3.10–3.14. The identity-specific fixtures cover SQLite. Other dialects require separate qualification under 5.3.

### 5.8 Reject conflicting declarations for shared SQL tables

**Implementation / acceptance:** Compare declarations for shared alias/table before creation; disallow incompatible types and constraints.

**Reported issue:** [#45](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/45) — [Main][P2] Reject conflicting declarations for shared SQL tables. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

extend_existing permits multiple resource declarations to alter one in-memory table model.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/db.py#L72-L85

**Required verification:**

- Configure two resources sharing one table with conflicting definitions; verify deterministic validation and no partial DDL.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

This is a static-review finding; reproduce and confirm scope before changing behavior. Do not treat the priority as a verified CVSS rating.

**Verification evidence:** Linux CPython 3.12.14 at 2b9b27e3228db66d0296f68f176261ff78b85020 plus framework/config.py and framework/db.py. In tests/test_shared_tables.py, 11 regressions failed before the change. Both declaration orders now reject type and constraint conflicts and late conflicts leave no SQLite file. Matching declarations permit different visibility policies. Shared table, reflected identity, rollback, config and roadmap suites passed 55 tests. Separate database aliases and live schema drift are outside this check. [Main CI 49395739408](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49395739408) passed at 168f1c03590e4872690b69bb1fbfad449fd0817a. Commit 328bd59 incorporates #202. Empty create declarations now fail before any DDL. See 2.8 for the combined SQLite and rollback checks.

### 5.9 Provide database pool saturation telemetry

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#85](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/85) — [Main][P2] Provide database pool saturation telemetry. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Pool sizes/timeouts are configurable but operators need actionable pool wait and exhaustion telemetry.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/db.py#L63-L69

**Required verification:**

- Saturate a small pool; confirm metrics distinguish pool pressure from query latency.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 6.0 Schema lifecycle and migrations

**Priority:** P0. **Ownership / inspect:** framework/db.py; framework/schema.py; framework/cli.py; framework/doctor.py; docs/30-Database-Schema-Lifecycle-and-Migrations.md; tests/test_schema_drift_contract.py.

**Contract:** Schema lifecycle separates validation from authorized migration. Detect drift and incompatible shared tables before accepting traffic; never improvise destructive DDL.

**Dependencies:** 1, 5; feeds 3, 7, 9, 28.

### 6.1 Separate create validate and migration authority

**Implementation / acceptance:** Production schema validation default per documented settings; explicit operator migrate/create, no implicit destructive DDL.

### 6.2 Reflect actual schema

**Implementation / acceptance:** Validate column types/nullability/PK/index/unique and dialect capabilities versus declared contracts before route activation.

**Verification evidence:** Partial for 5.7, 6.2 and 6.7 on 1a3ee8995fc8099b8e04766f1c53fc7f12e0bfdb plus framework/db.py. Five new cases failed before the fix in tests/test_reflected_identity.py. Existing SQLite tables with nonunique identity, missing columns or incompatible identity types now fail startup without changing file bytes. Linux CPython 3.12.14, pytest --cov=framework -q passed 433 with 17 skips, 82.93% coverage. Twelve local starts over ten existing unindexed INTEGER PRIMARY KEY tables took median 26.34 ms before checks (10 SQL statements), 152.94 ms with full reflection (160) and 55.54 ms with the SQLite snapshot (30), excluding disposal. Other dialects, non-key drift and deployment reporting remain unverified.

### 6.3 Plan migration before execution

**Implementation / acceptance:** Dry-run human-reviewed migration plan, backup, compatibility and rollback; reject destructive unknown changes rather than improvise.

### 6.4 Verify internal metadata migrations

**Implementation / acceptance:** Versioned internal schemas for API keys, editor, audit/media; startup checks and explicit migration with rollback where engine supports.

### 6.5 Handle shared database schema drift

**Implementation / acceptance:** Cross-project declaration comparison before open/route, migration ordering and no duplicate incompatible table creation.

### 6.6 Qualify deploy and rollback

**Implementation / acceptance:** Old/new server compatibility with schema versions, actual PostgreSQL/MySQL/SQLite fixtures; backup restore verified before release.

### 6.7 Plan and verify database schema drift

**Implementation / acceptance:** Provide a read-only drift report and deployment gate for column type, nullability and constraints; never auto-drop data.

**Reported issue:** [#46](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/46) — [Main][P2] Plan and verify database schema drift. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

create_all does not migrate an existing schema; current resource contract is not a migration plan.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/db.py#L133-L177

**Required verification:**

- Test existing tables with missing and incompatible columns on SQLite and PostgreSQL.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

This is a static-review finding; reproduce and confirm scope before changing behavior. Do not treat the priority as a verified CVSS rating.

## 7.0 CRUD resource and query semantics

**Priority:** P0. **Ownership / inspect:** framework/crud.py; framework/api_models.py; framework/routers/project.py; docs/29-Row-Ownership-and-Authorization.md; docs/32-API-Semantics-and-HTTP-Contracts.md.

**Contract:** CRUD exposes only declared resource fields/actions; filters, ordering, ownership, writes and batch operations share typed bounded contracts.

**Dependencies:** 1, 5, 6, 10, 11; feeds 3, 26.

### 7.1 Bind resources to declared tables

**Implementation / acceptance:** Expose only configured fields/actions and validated table identity; no generic arbitrary table read/write.

### 7.2 Validate create and patch payloads

**Implementation / acceptance:** Required/optional/default/null semantics, unknown field policy, finite numerics and bounded nested values; stable status/error shapes.

### 7.3 Enforce row ownership and tenant policy

**Implementation / acceptance:** Apply policy filters to list/read/update/delete/count/batch; deny before effect; prevent ownership changes through unauthorized payload.

### 7.4 Define deterministic filter and sort

**Implementation / acceptance:** Typed allowed fields/operators, null/order/collation semantics, tie breaker and bounded query complexity; bind values.

### 7.5 Define offset and cursor pagination

**Implementation / acceptance:** Explicit resource mode; stable PK tie-breaker and opaque validated cursor; offsets bounded, no snapshot guarantee unless supported.

### 7.6 Qualify missing/conflict outcomes

**Implementation / acceptance:** 404 vs denied exposure policy, unique conflict, stale optimistic revision and transaction rollback; no leaked SQL details.

### 7.7 Verify bulk and read consistency

**Implementation / acceptance:** Same authorization and validation in batch/list/count; request bytes and row limits, deterministic ordered response and documented atomicity.

## 8.0 MongoDB resource contract

**Priority:** P0. **Ownership / inspect:** framework/mongo.py; framework/runtime.py; docs/15-MongoDB.md; tests/test_v04_boundaries_and_runtime.py.

**Contract:** Mongo uses declared collections, bounded queries and explicit BSON fidelity; no promise SQL ledger or dialect behavior automatically transfers.

**Dependencies:** 1, 2, 10, 11; 3 consistency limits.

### 8.1 Define configured collection scope

**Implementation / acceptance:** Mongo resource aliases bound to declared database/collection and allowed fields/actions; no user-selected operator injection.

### 8.2 Preserve BSON and JSON contract

**Implementation / acceptance:** Explicit ObjectId/date/decimal/binary conversion and unsupported-type errors; roundtrip only documented representation.

### 8.3 Validate Mongo CRUD authorization

**Implementation / acceptance:** Same tenant/ownership semantics as configured resource, filter allowlist and bounded projections; no arbitrary Mongo operator expression.

### 8.4 Verify Mongo lifecycle and cancellation

**Implementation / acceptance:** Bound connect/pool/operation/shutdown; cleanup on partial startup and failed query, real integration fixture distinct from mock. **Verification evidence:** Partial at 0d4c075 plus framework/mongo.py, Linux Python 3.13. Three synthetic tests in tests/test_mongo_rollback.py failed before and passed after for selection failure, cancelled client close and caller cancellation. No live MongoDB evidence.

### 8.5 Document transaction and consistency limits

**Implementation / acceptance:** No claim SQL ledger protects Mongo or external effects; configured server topology and transaction support explicit.

### 8.6 Validate Mongo resource indexes before serving traffic

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#54](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/54) — [Main][P2] Validate Mongo resource indexes before serving traffic. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Mongo startup needs a contract for tenant/owner filters, uniqueness and declared sort indexes; unindexed production queries may degrade the service.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/mongo.py#L35-L74

**Required verification:**

- Test missing compound index and unique constraint against a real Mongo instance.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 8.7 Bound Mongo deep-offset query cost

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#55](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/55) — [Main][P2] Bound Mongo deep-offset query cost. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

skip(offset) can be expensive for large collections even with a bounded page size.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/mongo.py#L164-L180

**Required verification:**

- Verify extreme offsets fail early and cursor traversal returns each item once.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 8.8 Define Mongo BSON type fidelity

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#56](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/56) — [Main][P2] Define Mongo BSON type fidelity. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Mongo documents may include BSON-native values not representable directly in JSON; conversion and round trip require an explicit contract.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/mongo.py#L74-L98

**Required verification:**

- Round-trip representative BSON types and reject unsupported values without partial writes.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 8.9 Verify Mongo identifier ambiguity

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#57](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/57) — [Main][P2] Verify Mongo identifier ambiguity. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

String and BSON ObjectId identities require deterministic lookup when their textual forms coincide.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/mongo.py#L118-L128

**Required verification:**

- Insert both ID forms with same textual representation and verify get/update/delete cannot target the wrong row.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 8.10 Enforce Mongo operation deadlines independently of request timeout

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#58](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/58) — [Main][P2] Enforce Mongo operation deadlines independently of request timeout. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A request deadline alone does not guarantee database-side operation cancellation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/mongo.py#L164-L239

**Required verification:**

- Use a slow Mongo operation and confirm database resources release and the client receives a stable error.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 9.0 Named operations RPC and domain packs

**Priority:** P0. **Ownership / inspect:** framework/operations.py; framework/domain/packs.py; framework/hooks.py; docs/09-RPC-and-SQL-Operations.md; docs/08-Feature-Catalog.md.

**Contract:** Named RPC and domain packs compose reviewed primitives, permissions and transaction/effect rules; complex logic stays explicit, not opaque JSON execution.

**Dependencies:** 1, 3, 5, 7, 10, 11, 19.

### 9.1 Validate named operation contract

**Implementation / acceptance:** Explicit input schema, permission, timeout, result schema and operation ID; bind SQL parameters and no dynamic arbitrary SQL endpoint.

### 9.2 Separate read and write operation effects

**Implementation / acceptance:** Read-only guarantees from actual execution policy, explicit transaction/idempotency flags and unsupported external effects.

### 9.3 Qualify multi-statement SQL transaction

**Implementation / acceptance:** All coupled statements share declared business connection and transaction; rollback on error/cancel before commit.

### 9.4 Validate result shape and bytes

**Implementation / acceptance:** Bound rows/columns/encoded response, normalize supported JSON types; no unconstrained driver object serialization.

### 9.5 Keep domain packs composable

**Implementation / acceptance:** Messaging/social/gaming/economy recipes use configured primitives and explicit permission/ownership; no hidden global app state.

### 9.6 Test custom logic failure mapping

**Implementation / acceptance:** Business validation, conflict, timeout, dependency unavailable and unknown error distinct; sanitize diagnostics and maintain request correlation.

## 10.0 Authentication JWT JWKS and credential delegation

**Priority:** P0. **Ownership / inspect:** framework/security.py; framework/protection.py; framework/settings.py; docs/35-Credential-Delegation-JWT-and-Operator-Trust.md; tests/test_security.py; tests/test_v051_security.py.

**Contract:** Credential domains and validation are scoped by app/runtime identity; JWT/JWKS and API-key revocation must fail safely without cross-project cache reuse.

**Dependencies:** 1, 2, 15; feeds 11–13, 20–21.

### 10.1 Separate credential domains

**Implementation / acceptance:** Project API keys, bootstrap keys, JWT, operator token and Editor sessions never interchangeable; tenant/audience/scope binding.

### 10.2 Verify API key issuance storage

**Implementation / acceptance:** Hash secrets, one-time reveal where supported, rotate/revoke, least scopes and no plaintext logs; management endpoints separately authorized.

### 10.3 Validate JWT issuer audience and algorithms

**Implementation / acceptance:** Pinned allowlist, verify signature/exp/nbf/issuer/audience, reject alg confusion and malformed claims; no trust from unverified payload.

### 10.4 Bound external JWKS access

**Implementation / acceptance:** Trusted issuer/key URL, cache freshness and bounded timeout/size/refresh; no arbitrary URL from token headers, fail closed on unknown key.

### 10.5 Qualify Supabase integration

**Implementation / acceptance:** Verify JWT and configured PostgreSQL use, explicit subject/ownership mapping and no bypass of server resource policy.

### 10.6 Separate operator and readiness credentials

**Implementation / acceptance:** Operator surface configured independently and constant-time comparison where applicable; no privileged metadata exposed publicly.

### 10.7 Validate auth cache identity

**Implementation / acceptance:** Scope cache by runtime/project/principal/config generation, token expiry/revocation and bounded TTL; test existing regression and no cross-generation reuse.

### 10.8 Propagate API-key revocation across workers

**Implementation / acceptance:** Provide optional shared invalidation or version check, with explicit maximum staleness and safe fallback.

**Reported issue:** [#53](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/53) — [Main][P1] Propagate API-key revocation across workers. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Documented short cross-worker revocation window can be unacceptable for sensitive deployments.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/KNOWN_LIMITATIONS.md

**Required verification:**

- Authenticate on two workers, revoke on one and verify configured revocation bound on both.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** At `d3c54e0de76de4eb576464fee8fd81f0200b7b2b` on Linux CPython 3.12.14, `python -m pytest -q tests/test_auth_cache_runtime_identity.py tests/test_api_key_inventory.py` passed all 8 tests. Two processes authenticated through independent engines against one SQLite file. After the writer committed revocation, both received 401 with caching disabled and the reader received 401 after the 0.25 s cache window. `framework/security.py:authenticate_request` checks the shared row on every request at TTL zero. A separate fake-clock test includes database latency in the positive TTL. This requires consistent reads and does not cover replica lag or active connections. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53220695874).

### 10.9 Define bounded JWKS refresh under key rotation

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#74](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/74) — [Main][P1] Define bounded JWKS refresh under key rotation. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

JWKS rotation needs predictable recovery and bounded refresh behavior across concurrent authentication attempts.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/security.py#L50-L138

**Required verification:**

- Rotate signing key under concurrent traffic; verify no stale-key acceptance beyond policy and bounded fetches.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `4a7d407cb7d35d02a2ddfccdc8c1fd79f26f76da` on Linux CPython 3.12.14, `python -m pytest -q --cov=framework` passed 489 tests with 18 skipped. In `tests/test_v052_latency.py`, 50 initial verifications and 25 concurrent verifications after key rotation used two provider fetches total. The old key and wrong issuer returned 401. `tests/test_v052_regressions.py` confirmed per-caller expiry, outage cooldown, failure counts and recovery. `framework/security.py` now joins outstanding refreshes before checking cooldown and `framework/observability.py` counts each fetch once. The provider transport was simulated. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182919841).

### 10.10 Define JWT clock skew and maximum token lifetime

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#75](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/75) — [Main][P2] Define JWT clock skew and maximum token lifetime. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

External issuer interoperability and credential lifetime policy require explicit bounds on accepted temporal claims.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/security.py#L138-L246

**Required verification:**

- Test expired, not-yet-valid, excessively long-lived and valid tokens against a deterministic clock.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 10.11 Bound API-key management listing

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#76](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/76) — [Main][P2] Bound API-key management listing. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Credential administration must remain responsive as key counts grow.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/security.py#L656-L669

**Required verification:**

- Seed a large key inventory and verify bounded responses, stable ordering and permissions.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_api_key_inventory.py` passed as part of a 50-test selection. `framework/security.py:list_api_keys` and `framework/routers/project.py` — With 400 seeded keys, the 100-item default page and descending cursor returned every original in-scope key exactly once despite a new insert. Filters preceded limits, metadata omitted hashes and raw keys, and unauthorized reads returned 401/403. This SQLite fixture does not measure production latency. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

## 11.0 Authorization RBAC row ownership and tenants

**Priority:** P0. **Ownership / inspect:** framework/security.py; framework/protection.py; framework/editor_identity.py; framework/crud.py; docs/29-Row-Ownership-and-Authorization.md; tests/test_role_inheritance.py.

**Contract:** Every resource, operation and management path enforces effective scoped permissions and ownership on the server; UI hints are never authority.

**Dependencies:** 1, 10; feeds 7–9, 17–23.

### 11.1 Enforce deny by default

**Implementation / acceptance:** Unknown scope/action/role/project fails closed; no UI/client-only authorization.

### 11.2 Qualify resource/operation permissions

**Implementation / acceptance:** Method/action/resource permission, allowed fields and ownership predicate composed; all reads and writes same policy.

### 11.3 Validate role inheritance

**Implementation / acceptance:** Detect cycles, rank escalation and wildcard widening; inherited deny preserved, deterministic effective privileges.

### 11.4 Isolate tenant and application data

**Implementation / acceptance:** Project prefix, business DB/collection, cache keys/events/audit identity; test same IDs across independent tenants.

### 11.5 Apply delegated access bounds

**Implementation / acceptance:** Manager cannot create role at/above own rank or grant absent permission; literal child path containment and wildcard match per server contract.

### 11.6 Verify authorization under concurrent changes

**Implementation / acceptance:** Revocation/membership change and stale sessions/cache; transactional updates and no privilege resurrection.

## 12.0 Rate limits concurrency and memory admission

**Priority:** P0. **Ownership / inspect:** framework/rate_limit.py; framework/protection.py; framework/cache.py; framework/factory.py; docs/40-Rate-Limiting-Overload-and-High-RPS.md; tests/test_concurrency_pending_budget.py; tests/test_memory_limiter_metrics.py.

**Contract:** Rate, concurrent/pending work and estimated memory are independent admission budgets; overload response and Redis outage policy must be explicit.

**Dependencies:** 2, 10, 11, 13, 14; feeds 16–18, 24.

### 12.1 Bound rate limiter cardinality

**Implementation / acceptance:** Per-policy tenant/principal buckets with TTL and maximum keys; overflow behavior explicit, no unrelated identity mixing.

### 12.2 Define distributed and local policy

**Implementation / acceptance:** Redis atomic limit vs local fallback, configured fail-open/fail-closed behavior and observable degraded state; no claim global limit during outage.

### 12.3 Bound pending admission queue

**Implementation / acceptance:** Semaphore/concurrency and maximum waiters with deadline; reject overload before expensive allocations, cancellation releases permit.

### 12.4 Qualify request memory admission

**Implementation / acceptance:** Account configured request/response buffers and active work; measure real RSS separately, metrics never claim exact process allocation from estimates.

### 12.5 Expose overload semantics

**Implementation / acceptance:** 429/503 distinction and bounded Retry-After where applicable, stable request ID and no automatic unsafe mutation retry.

### 12.6 Benchmark high-RPS workloads

**Implementation / acceptance:** Fixed corpus/config/backend, latency percentiles/error/saturation/RSS and throughput; compare before/after and report dependency limits.

### 12.7 Separate overflow limiter policy buckets

**Implementation / acceptance:** Define bounded overflow isolation and deterministic fairness; retain global abuse protection.

**Reported issue:** [#47](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/47) — [Main][P2] Separate overflow limiter policy buckets. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

At overflow capacity the shared fallback mixes rate policies, creating cross-policy interference.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/rate_limit.py#L37-L70

**Required verification:**

- Stress many policy combinations and verify one policy cannot reset or consume another policy's budget.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** At `ed8b60506e28493b2403dc37b0a8a4c61ceaa95e` on Debian 13 and Python 3.12.14, `python -m pytest -q tests/test_memory_limiter_metrics.py tests/test_v04_factory_http.py tests/test_rate_limit.py tests/test_v04_hardening.py` passed 21 tests. A controlled clock and 100 occupied identity buckets left room for 128 distinct overflow policies. Another 256 policies received 503. Existing budgets still returned 429 when exhausted. Cleanup reclaimed idle, refilled policies without forgiving slower debt. [CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53260628708) passed. This checks isolation, not throughput.

### 12.8 Ensure distributed rate limit behavior through Redis outages

**Implementation / acceptance:** Define fail-open/closed policy, reconnect behavior, bounded timeout and health signals.

**Reported issue:** [#49](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/49) — [Main][P2] Ensure distributed rate limit behavior through Redis outages. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Redis limiter has no explicit recovery state at its backend boundary; failure-mode behavior needs integration verification.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/rate_limit.py#L81-L125

**Required verification:**

- Inject Redis disconnect, timeout and recovery during traffic; verify policy and recovery without restart.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** At `6147c0a79527a7912dbddfb0670db6454f839b68` on Debian 13 and Python 3.12.14, `python -m pytest -q --cov=framework` passed 531 tests with 19 skipped. The HTTP and WebSocket fixtures covered both failure policies. Against an isolated Redis 8.0.2 Unix socket with redis-py 6.2.0 and 8.2.1, `python -m pytest -q tests/test_external_services.py -k redis` passed five tests per client including a lost EVAL reply with no duplicate charge. In a separate local experiment a 1.6 second server pause led to 503 after about one second. Stopping Redis degraded readiness under either policy. Restarting it restored PING and enforcement on the same limiter. No persistence or failover guarantee. [CI](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53261391675), [CodeQL](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53261391680) and [builds](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53261391652) passed.

## 13.0 Cache invalidation and shared state

**Priority:** P0. **Ownership / inspect:** framework/cache.py; framework/runtime.py; framework/crud.py; docs/03-Performance-and-Cache.md; tests/test_cache.py; tests/test_auth_cache_runtime_identity.py.

**Contract:** Cache is optional, scoped by identity and generation, and invalidated after committed effects; dependency degradation cannot widen access.

**Dependencies:** 2, 3, 4, 10–12.

### 13.1 Define cache ownership and keys

**Implementation / acceptance:** Project, resource, effective permission, query and generation identity; never share protected results across tenants/principals.

### 13.2 Validate TTL and size budgets

**Implementation / acceptance:** Bound cache entries/bytes and expiration; no unbounded local or Redis keys; explicit cache-disabled mode.

### 13.3 Invalidate after committed effects

**Implementation / acceptance:** Only after commit, failure/retry and mutation scope; stale cache policy explicit, no false strong consistency across stores.

### 13.4 Qualify cache failure and reconnect

**Implementation / acceptance:** Redis outage and restart, fallback/disabled behavior, bounded timeout and no poisoning; cache cannot alter authorization.

### 13.5 Prevent stampede where justified

**Implementation / acceptance:** Bound coalescing/single-flight per authorized key, cancellation cleanup, no lock held across unrelated operations.

### 13.6 Measure cache benefit

**Implementation / acceptance:** Cache hit/miss latency and backend saturation, compare cold/warm and payload sizes; avoid caching sensitive data without policy.

## 14.0 HTTP framing request and response contracts

**Priority:** P0. **Ownership / inspect:** framework/factory.py; framework/protection.py; framework/responses.py; framework/api_models.py; docs/32-API-Semantics-and-HTTP-Contracts.md; tests/test_http_framing.py; tests/test_http_response_bounds.py.

**Contract:** Canonical HTTP framing, body/status/response semantics and deadlines protect request lifecycle before and after response headers; clients consume this contract.

**Dependencies:** 1, 12, 15; feeds 16–18, 20, 26.

### 14.1 Validate request framing

**Implementation / acceptance:** Reject malformed/conflicting Content-Length/Transfer-Encoding and over-budget streaming input at trusted boundary; no ambiguous request parsing.

### 14.2 Bound decoded request body

**Implementation / acceptance:** Content bytes, JSON depth/items/finite values, multipart limits, before allocation where possible; 413/422 accurate.

### 14.3 Define response envelope

**Implementation / acceptance:** Status/data/error/request ID, cache/idempotency markers and content-type; stable JSON semantics across server/TS/SDK/Editor.

### 14.4 Bound response bytes and rows

**Implementation / acceptance:** Serialize with size limits, streaming backpressure and cancellation; no huge intermediate buffer or leaked partial success.

### 14.5 Define deadline before headers

**Implementation / acceptance:** Timeout before start returns explicit status; cancellation and dependency operation deadline propagated; no duplicate response start.

### 14.6 Qualify error middleware

**Implementation / acceptance:** Sanitized exception response, request correlation, no secrets/stack traces in production; preserve expected headers and status.

### 14.7 Validate HTTP methods and semantics

**Implementation / acceptance:** HEAD/OPTIONS, CORS preflight, 204/no-body and method-not-allowed, conditional request conflicts; no unsafe mutation semantics hidden.

### 14.8 Harden timeout semantics after response headers

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#60](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/60) — [Main][P2] Harden timeout semantics after response headers. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

HTTP response start changes what timeout recovery is possible; streaming paths need explicit behavior.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/protection.py#L47-L90

**Required verification:**

- Exercise slow pre-header and mid-stream handlers and verify valid ASGI message ordering.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 15.0 Reverse proxy TLS hosts and network trust

**Priority:** P0. **Ownership / inspect:** framework/factory.py; framework/protection.py; framework/settings.py; deploy/nginx; docs/31-Reverse-Proxy-Trust-TLS-and-Client-IP.md.

**Contract:** Direct peer, configured trusted proxy, host/TLS and CORS establish transport trust; forwarded metadata never elevates untrusted peers.

**Dependencies:** 1; feeds 10, 14, 20, 28.

### 15.1 Honor forwarded headers only from trusted peer

**Implementation / acceptance:** Trusted proxy CIDRs, direct socket identity and normalized IP chain; reject spoofed external forwarding.

### 15.2 Validate host and TLS policy

**Implementation / acceptance:** Allowed hosts, HTTPS required for configured management surface and explicit dev loopback; no header-based bypass.

### 15.3 Constrain CORS origins

**Implementation / acceptance:** Explicit allowed origins/credentials/methods/headers, no wildcard credential configuration; test denied preflight.

### 15.4 Qualify reverse proxy deployment

**Implementation / acceptance:** Nginx and cPanel/Passenger timeouts/body limits/path prefix, health and actual TLS; no arbitrary remote management exposure.

### 15.5 Keep production defaults safe

**Implementation / acceptance:** Doctor reports insecure legacy mode, weak secrets, missing proxy trust and disabled TLS; startup reject unsafe documented settings.

### 15.6 Document TLS termination boundaries

**Implementation / acceptance:** Certificate custody outside app where appropriate, HSTS/proxy configured at right layer, no trust-all certificates.

## 16.0 Outbound HTTP gateway and data sources

**Priority:** P0. **Ownership / inspect:** framework/datasources.py; framework/services/http_client.py; docs/10-Data-Sources-and-API-Gateway.md; docs/37-Outbound-HTTP-and-Egress-Security.md; tests/test_external_services.py.

**Contract:** Outbound data source/gateway uses explicitly configured destinations, bounded transport and scoped credential delegation; no implicit forwarding or arbitrary egress.

**Dependencies:** 1, 2, 10–12, 14, 15.

### 16.1 Validate configured outbound destinations

**Implementation / acceptance:** Allowlist scheme/host/port, DNS resolution and IP policy; reject private/link-local/metadata endpoints unless explicitly authorized safe configuration.

### 16.2 Protect redirect and DNS rebinding boundaries

**Implementation / acceptance:** Validate every redirect and resolved address at connection time per policy; no cross-origin credential forwarding.

### 16.3 Bound outbound pools and bodies

**Implementation / acceptance:** Connect/read/write/pool/total deadlines, response bytes, request bytes and concurrency, stream cleanup on cancellation.

### 16.4 Define credential delegation

**Implementation / acceptance:** Explicit header/credential mapping per trusted destination; never forward arbitrary user auth or cookies by default.

### 16.5 Classify dependency failure

**Implementation / acceptance:** Timeout/unavailable/invalid payload/HTTP status distinct, bounded safe retries only, no external mutation replay by default.

### 16.6 Validate datasource response mapping

**Implementation / acceptance:** Typed input/output mapping, JSON bounds and field filtering, no eval or unreviewed arbitrary transformations.

### 16.7 Qualify gateway integration

**Implementation / acceptance:** Local deterministic fixtures for allowed/denied destinations and failure, no real external scan or production secrets.

## 17.0 Realtime channels event hubs and backpressure

**Priority:** P0. **Ownership / inspect:** framework/events.py; framework/routers/project.py; framework/runtime.py; docs/33-Realtime-Delivery-and-Backpressure.md.

**Contract:** Realtime event delivery is bounded best-effort unless a separate durable mechanism is explicitly configured; subscriber ownership and delivery gaps are visible.

**Dependencies:** 2, 4, 11–14; 3 for effect ordering.

### 17.1 Authorize subscriptions and publishes

**Implementation / acceptance:** Project/channel/action/tenant policy at connect and dispatch; no unscoped broadcast or cross-generation listener.

### 17.2 Bound subscriber queues

**Implementation / acceptance:** Explicit queue limit/drop/disconnect policy and resource cleanup; slow reader cannot exhaust producer memory.

### 17.3 Define delivery semantics

**Implementation / acceptance:** In-process/Redis pubsub not durable broker; ordering scope, gaps and reconnect recovery explicit, no exactly-once claim.

### 17.4 Qualify WebSocket/SSE lifecycle

**Implementation / acceptance:** Handshake/auth, ping/heartbeat, cancellation, disconnect, transport send deadline and shutdown; WSGI limitations explicit.

### 17.5 Separate event from transaction commit

**Implementation / acceptance:** Events emitted only according to declared effect contract, no false success before commit; outbox future separate.

### 17.6 Test fanout under load

**Implementation / acceptance:** Bound publishers/subscribers/labels/tasks, measured queue depth/latency and overload behavior across worker modes.

### 17.7 Expose realtime delivery gaps to clients

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#64](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/64) — [Main][P2] Expose realtime delivery gaps to clients. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Best-effort queue overflow may lose events without the client knowing it needs a resync.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/events.py#L32-L68

**Required verification:**

- Overflow a slow subscriber and verify it detects the gap and can recover state.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 17.8 Retire unused Redis event listeners

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#65](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/65) — [Main][P2] Retire unused Redis event listeners. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Per-channel listener lifecycle needs explicit cleanup when the final subscriber leaves.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/events.py#L134-L195

**Required verification:**

- Repeatedly connect and disconnect across many channels; assert task and Redis subscription counts return to baseline.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `e9d66aade085c4df3beaf1d70a8a9478132b0056` (Linux CPython 3.12.14), `python -m pytest -q tests/test_night_resilience.py` passed as part of a 54-test selection. In `framework/events.py`, the shared Redis listener survived one socket closing and retired on last disconnect or failure. These local tests use fakes. The [live Redis 8 job](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555/job/164815437418) ran `pytest -q` with TEST_REDIS_URL on Python 3.13 (507 passed, 10 skipped). Its `tests/test_external_services.py` fixture connects and disconnects 20 distinct channels and checks that Redis subscriptions, listener state and sockets return to baseline. This does not promise durable replay. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555).

### 17.9 Bound realtime transport send duration

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#66](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/66) — [Main][P2] Bound realtime transport send duration. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A stalled socket sender can hold connection resources even with bounded queue size.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/events.py#L69-L106

**Required verification:**

- Use a nonreading peer and verify sender exits within deadline and capacity is reclaimed.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `e9d66aade085c4df3beaf1d70a8a9478132b0056` (Linux CPython 3.12.14), `python -m pytest -q tests/test_event_timeout.py` passed as part of a 54-test selection. With a 20 ms send budget in `framework/events.py`, a simulated nonreading socket stopped sending and requested close code 1013, including when the close handshake stalled. The single slot accepted a replacement within the one-second test bound. See `docs/33-Realtime-Delivery-and-Backpressure.md`. The ASGI transport must honor cancellation. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555).

## 18.0 Media upload storage and consistency

**Priority:** P0. **Ownership / inspect:** framework/media.py; framework/file_safety.py; framework/io_tasks.py; docs/05-Media.md; docs/39-Media-Consistency-Quotas-and-Batch-Semantics.md; tests/test_media_io_lifecycle.py.

**Contract:** Media storage owns private stage, validated metadata, quotas and safe managed paths; file and database partial failures are reconciled honestly.

**Dependencies:** 2, 3, 11, 12, 14.

### 18.1 Validate upload content and size

**Implementation / acceptance:** Bound request/part count/file bytes and allowed content type, sanitized name, no untrusted executable serving or path traversal.

### 18.2 Confine media paths

**Implementation / acceptance:** Managed root canonical path and no-follow checks, unique generated identity; no overwrite/delete arbitrary filesystem paths.

### 18.3 Stage upload and metadata transaction

**Implementation / acceptance:** Private temporary file, durable publish and metadata update with compensation/reconciliation on partial failure.

### 18.4 Enforce access and quotas

**Implementation / acceptance:** Owner/tenant/project permissions for upload/read/delete, atomic quota accounting under concurrency and explicit over-limit response.

### 18.5 Bound download and range behavior

**Implementation / acceptance:** Stream bounded bytes, correct content headers and cancellation cleanup; safe names and no arbitrary file serving.

### 18.6 Define deletion and orphan recovery

**Implementation / acceptance:** Retention and safe reconciliation of managed files only, preserve user files and report DB/file inconsistency.

### 18.7 Evaluate object storage adapters

**Implementation / acceptance:** Future S3/R2-compatible adapter with explicit ownership, signed URL expiry, quota/consistency and provider failure; not current guarantee.

## 19.0 Hooks plugins and custom code trust

**Priority:** P0. **Ownership / inspect:** framework/hooks.py; framework/operations.py; framework/config.py; docs/05-Plugins-and-Custom-Logic.md; docs/12-Client-SDK-and-Plugins.md.

**Contract:** Trusted local hooks and future plugins expose explicit project context, compatibility and lifetime; no sandbox or general-purpose expression claim.

**Dependencies:** 1, 2, 3, 9, 10–11.

### 19.1 Keep hooks trusted and explicit

**Implementation / acceptance:** Reviewed Python loaded only from authorized app paths/config, no remote untrusted code sandbox claim or runtime arbitrary eval.

### 19.2 Define hook lifecycle and context

**Implementation / acceptance:** Typed inputs, effective identity, project-scoped services and timeout/cancellation; do not mutate unrelated runtime state.

### 19.3 Separate hook restart from JSON reload

**Implementation / acceptance:** Python changes require documented worker reload, stale generations and active requests drained; no unpredictable module reimport.

### 19.4 Bound custom work and error handling

**Implementation / acceptance:** Async or worker execution where suitable, timeout not guarantee of thread termination; sanitize errors and maintain effect contract.

### 19.5 Define plugin compatibility metadata

**Implementation / acceptance:** Future versioned API and capability declarations, explicit trust and reviewed activation, no silent execution of downloaded code.

### 19.6 Provide supported integration recipes

**Implementation / acceptance:** Named hooks/operations, middleware/events/jobs only through documented extension boundary; tests and sample config separate from main source tree.

## 20.0 Editor control plane boundary and document API

**Priority:** P0. **Ownership / inspect:** framework/editor_api.py; framework/editor_identity.py; framework/editor_database.py; framework/file_safety.py; docs/42-Editor-Control-Plane.md; schemas/editor-graph.schema.json; tests/test_editor_save_lifecycle.py.

**Contract:** Editor management is separately opt-in and separately authenticated; scoped documents, revisions, graph metadata and read-only database browse use server policy.

**Dependencies:** 1, 5, 10–11, 14–15, 21.

### 20.1 Disable management surface by default

**Implementation / acceptance:** /__forge/editor/v1 absent unless enabled; app credentials and operator token cannot authenticate; HTTPS/host/IP trust enforced.

### 20.2 Confine project and document access

**Implementation / acceptance:** Explicit project allowlist, config/graph/hook categories and allowed/denied globs; canonical roots, no symlink escape or arbitrary file read.

### 20.3 Validate conditional document writes

**Implementation / acceptance:** SHA-256 revision precondition, conflict without overwrite, bounded UTF-8/JSON/schema validation and atomic replacement.

**Verification evidence:** Partial at da381b43481a74f2ad2d676f3039405e71166acc plus framework/editor_api.py. On Linux x86_64 with CPython 3.13.5, `pytest -q tests/test_editor_save_lifecycle.py tests/test_v042_hardening_editor.py` passed 18 tests. Four initial regressions now reject invalid JSON with 422 before staging or graph validation. Temporary file bytes were preserved and parsing ran on the save worker. `pytest -q tests` passed 401, skipped 17. Distributed filesystem and native platform behavior remain unverified.

### 20.4 Validate graph and hook gates

**Implementation / acceptance:** EDITOR_ALLOW_GRAPHS/HOOKS/CREATE_PROJECTS and scoped role permissions; graph schema authoritative, no execution by merely editing.

### 20.5 Qualify read-only database browser

**Implementation / acceptance:** Declared alias/table allowlists and bound query/rows/columns/bytes; no SQL console write or arbitrary query by user.

### 20.6 Expose capability and error contract

**Implementation / acceptance:** Typed features/permissions/session/revision/request ID and unavailable/denied distinctions; Editor/SDK contract fixtures.

### 20.7 Preserve local project data on failure

**Implementation / acceptance:** Atomic creation/save, external edits and rollback/reload outcomes; no false successful deployment if candidate runtime fails.

### 20.8 Cap Editor database browse response by bytes

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#68](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/68) — [Main][P2] Cap Editor database browse response by bytes. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

A row count limit does not bound serialized size for large JSON/text/blob fields.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_database.py#L74-L139

**Required verification:**

- Browse a table containing oversized fields; verify bounded memory, latency and explicit truncation.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 20.9 Document management prefix and opt-in

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** docs/42-Editor-Control-Plane.md declares /__forge/editor/v1 and EDITOR_API_ENABLED; physical exposure not tested here.

## 21.0 Editor account founder roles and sessions

**Priority:** P0. **Ownership / inspect:** framework/editor_identity.py; framework/editor_api.py; framework/security.py; docs/42-Editor-Control-Plane.md; tests/test_v050_editor_collaboration.py.

**Contract:** Founder setup, accounts, sessions and membership are internal metadata with rank/delegation rules; no credential domain crossover or UI authorization.

**Dependencies:** 10, 11, 15; feeds 20, 22–23.

### 21.1 Qualify one-time Founder setup

**Implementation / acceptance:** Atomic first account transaction, setup secret one-time, disable setup/remove secret after commit, production reject weak/legacy configuration.

### 21.2 Keep sessions separate and private

**Implementation / acceptance:** jfe_session token exact format, hash at rest, idle/absolute expiry and user-agent binding policy; plaintext only one-time response.

### 21.3 Validate login and credential policy

**Implementation / acceptance:** Password hashing, bounded auth attempts and safe diagnostics, no account enumeration or insecure recovery.

### 21.4 Enforce rank and delegation

**Implementation / acceptance:** Founder immutable, predefined roles and custom lower rank, permission/document/database allow and inherited deny, global/project memberships.

### 21.5 Revoke session on account disable

**Implementation / acceptance:** Every authorized management action revalidates active membership/session policy; concurrent role/disable and session revocation tested.

### 21.6 Document operator recovery and auditing

**Implementation / acceptance:** Explicit founder recovery policy, no backdoor or arbitrary role escalation; audit membership/session changes with secret redaction.

### 21.7 Support Editor session inventory and revocation

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#77](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/77) — [Main][P1] Support Editor session inventory and revocation. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Operators need to inspect and revoke individual active sessions after device loss or personnel changes.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L672-L734

**Required verification:**

- Verify one session can be revoked without affecting another and unauthorized users cannot revoke others.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_v050_editor_collaboration.py` passed as part of a 50-test selection. `framework/editor_api.py` and `framework/editor_identity.py` — An account could list and revoke one session while another remained valid. A cross-account request returned 403. Founder revocation invalidated both target sessions with one audit event and self-revocation invalidated the caller. The fixture checks subsequent authentication, not cancellation of in-flight work. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

### 21.8 Implement Editor credential recovery policy

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#78](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/78) — [Main][P1] Implement Editor credential recovery policy. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Password loss or compromise requires a controlled recovery path rather than permanent account lockout or informal database edits.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L649-L726

**Required verification:**

- Test expired/reused recovery credentials, unauthorized recovery and old-session invalidation.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `ad6c17c9a4c6865d026b84e017e911eeac9b3b48` on Debian Linux CPython 3.12.14, `python -m pytest -q tests/test_v050_editor_collaboration.py tests/test_editor_login_retention.py` passed 22 tests. The SQLite HTTP fixture exercised `framework/editor_identity.py` and `framework/editor_api.py`. Concurrent redemption returned one 204 and one 401. Unauthorized, expired, rotated, disabled and reused credentials were rejected. Both prior sessions failed, the new password worked and a failed audit write rolled back consumption and revocation. An intervening password change prevented login with stale credentials. Full suite 506 passed, 18 skipped. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53224365922). [All platform builds passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53224365817). This covers Founder-mediated member recovery. Founder custody and private delivery remain operator responsibilities.

### 21.9 Bound Editor collaboration login attempt retention

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#79](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/79) — [Main][P2] Bound Editor collaboration login attempt retention. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Login attempt tracking needs retention and cardinality controls to avoid persistent growth under churn.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L610-L648

**Required verification:**

- Generate many unique attempts and advance clock; assert bounded retained records and active lockouts.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `704a988f16aebc4074c5f9bb7f01c561d0555605` on Linux CPython 3.12.14, `python -m pytest -q tests/test_editor_login_retention.py` exercises two SQLite engines, 300 expired keys and a frozen clock. Counts fell from 302 to 175, 48 and 5 on successive failed attempts. The active lock retained its 239-second retry delay. Concurrent failures shared one lock. Cleanup is demand-driven and does not impose a fixed limit on live keys. Full suite 501 passed, 18 skipped. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53223001882).

### 21.10 Make Editor membership updates concurrency-safe

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#80](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/80) — [Main][P1] Make Editor membership updates concurrency-safe. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Simultaneous membership changes need explicit optimistic concurrency semantics to avoid lost administrative updates.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L1090-L1165

**Required verification:**

- Race two administrative edits and verify conflict or deterministic merge without privilege inconsistency.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `aac8b09b70ab9af51640a58fecb62ba171864ad6` (Linux CPython 3.12.14), `python -m pytest -q tests/test_v050_editor_collaboration.py` passed all 15 tests. Two SQLite writers using the same membership revision received 204 and 409. Only the winning assignment persisted. Concurrent conditional disable and unconditional reassignment of the Founder both returned 403 with the original revision, membership and active status intact. See `framework/editor_identity.py:replace_memberships` and `docs/42-Editor-Control-Plane.md`. Legacy edits to other accounts remain unconditional. Server-side row locking on other databases was not exercised in this fixture. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53182386495).

## 22.0 Collaboration messages notes attachments

**Priority:** P1. **Ownership / inspect:** framework/editor_api.py; framework/editor_identity.py; framework/file_safety.py; framework/io_tasks.py; docs/42-Editor-Control-Plane.md; tests/test_editor_attachment_io.py.

**Contract:** Collaboration records are scoped to authorized workspace/project/room membership; bounded messages, notes, invitations and attachments have lifecycle and retention.

**Dependencies:** 18, 20, 21.

### 22.1 Model workspace and membership scope

**Implementation / acceptance:** Project/space/room ownership, permission and member identity; all messages/notes/attachments scoped and server-authorized.

### 22.2 Qualify message creation and edits

**Implementation / acceptance:** Stable IDs, server time/order, bounded text and attachment references; no unauthorized room or duplicate accidental mutation.

### 22.3 Validate notes and attachment references

**Implementation / acceptance:** Version/ownership checks, file names and content bounds, no path traversal, shared link only authorized member.

### 22.4 Stage attachment upload and download

**Implementation / acceptance:** Bound stream and private temp file, atomic commit, hash/size metadata where supported; cleanup and no partial visible attachment.

### 22.5 Define invitation lifecycle

**Implementation / acceptance:** Scoped single-use expiring invitation, revocation/role ceiling and no token logs or reusable generic API credential.

### 22.6 Test concurrent membership and history

**Implementation / acceptance:** Remove user while paging/uploading, cross-room isolation and immutable ordering; Editor/SDK compatible response shapes.

### 22.7 Add stable collaboration message pagination

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#81](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/81) — [Main][P2] Add stable collaboration message pagination. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Timestamp-only before pagination needs a deterministic tie-breaker for messages with identical timestamps.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L1229-L1243

**Required verification:**

- Insert many identical-timestamp messages; traverse all pages without gaps or duplicates.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** At `e9d66aade085c4df3beaf1d70a8a9478132b0056` (Linux CPython 3.12.14), `python -m pytest -q tests/test_v050_editor_collaboration.py` passed as part of a 54-test selection. The SQLite history test traversed 13 equal-timestamp messages in five pages with no duplicates or gaps. `framework/editor_identity.py:list_messages` and `framework/editor_api.py` rejected cross-room cursors with 410 and mixed cursor/before with 422. Legacy timestamp filtering remained available. See `docs/42-Editor-Control-Plane.md`. Concurrent backfills are outside this fixture. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555).

### 22.8 Enforce collaboration storage retention lifecycle

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#82](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/82) — [Main][P2] Enforce collaboration storage retention lifecycle. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Attachment metadata and files need coordinated retention and orphan reconciliation distinct from upload cancellation.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L1329-L1396

**Required verification:**

- Seed expired attachments and orphan metadata/files; verify safe reconciliation without touching active content.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 23.0 Voice video call signaling and privacy

**Priority:** P1. **Ownership / inspect:** framework/editor_call_client.py; framework/editor_call_script.py; framework/editor_api.py; docs/42-Editor-Control-Plane.md; tests/test_editor_call_browser.py.

**Contract:** Calls use scoped one-time tickets and bounded signaling; WebRTC media path and actual deployment/device support distinct from HTTP signaling.

**Dependencies:** 15, 20–22.

### 23.1 Define call and participant authorization

**Implementation / acceptance:** Workspace/room membership, scoped ticket and expiry, no unauthorized signaling or call joining.

### 23.2 Keep ticket handling private

**Implementation / acceptance:** Exact token type, browser URL fragment rather than server log/query, same-origin signaling API and no credential forwarding.

### 23.3 Bound signaling messages and state

**Implementation / acceptance:** Offer/answer/ICE size/count/time, participant lifetime, cleanup on leave/disconnect; no unbounded polling/state.

### 23.4 Validate ICE/TURN configuration

**Implementation / acceptance:** Operator-configured authorized ICE endpoints and short-lived credentials, no embedded production secret; no claim peer media stays local if relay used.

### 23.5 Qualify actual browser contract

**Implementation / acceptance:** Two-party audio/video, mute/camera/end, permission denied and reconnect; Playwright fixture separate from hardware/network.

### 23.6 Document transport and privacy limits

**Implementation / acceptance:** HTTP signaling revision 2, WebRTC peer/relay media path, no recording by default or hidden device access.

### 23.7 Expire stale call participants and signaling state

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#83](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/83) — [Main][P2] Expire stale call participants and signaling state. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Abandoned collaboration calls require bounded persisted participant and signaling lifecycle.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/editor_identity.py#L1527-L1604

**Required verification:**

- Disconnect a participant without graceful leave; verify expiration, cleanup and rejoin behavior.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 24.0 Audit observability metrics and readiness

**Priority:** P0. **Ownership / inspect:** framework/audit.py; framework/observability.py; framework/readiness.py; framework/factory.py; docs/38-Operational-Endpoints-Metrics-and-Readiness.md.

**Contract:** Audit and observability must be redacted, bounded and semantically honest; dependency readiness and best-effort versus durable delivery are distinct.

**Dependencies:** 2, 4, 10–18, 20–23.

### 24.1 Define liveness readiness and metrics access

**Implementation / acceptance:** Process alive vs required dependencies ready, operator restrictions and no secrets/config dump in public endpoint.

### 24.2 Correlate request lifecycle

**Implementation / acceptance:** Server-generated/validated request ID, sanitized logs and operation outcome, tenant label only where bounded and safe.

### 24.3 Bound audit queue and failure policy

**Implementation / acceptance:** Explicit best-effort vs durable mode, overflow/drop/deny policy with metrics; no false immutable compliance ledger claim.

### 24.4 Expose latency and error metrics

**Implementation / acceptance:** Bound route templates and label cardinality, dependency/pool saturation, avoid raw IDs/tokens and stale generation metrics.

### 24.5 Qualify health probe isolation

**Implementation / acceptance:** Cached bounded dependency checks, separate readiness policy and no cascading pool exhaustion under repeated probes.

### 24.6 Document observability deployment

**Implementation / acceptance:** Prometheus exporter access, retention and alert thresholds, privacy-safe diagnostics and measured SLO proposals.

### 24.7 Avoid readiness probe amplification

**Implementation / acceptance:** Coalesce concurrent probes and cache results briefly with an explicit freshness bound.

**Reported issue:** [#50](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/50) — [Main][P2] Avoid readiness probe amplification. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Each readiness request constructs probes for every backend; frequent probes can compete with normal traffic.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/readiness.py#L10-L45

**Required verification:**

- Drive concurrent readiness requests against slow dependencies and verify bounded probe count and latency.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

**Verification evidence:** At `e9d66aade085c4df3beaf1d70a8a9478132b0056` (Linux CPython 3.12.14), `python -m pytest -q tests/test_v04_factory_http.py tests/test_v052_regressions.py` passed as part of a 54-test selection. Twenty concurrent ASGI requests shared one blocked probe in `framework/readiness.py` and completed within the three-second test bound. The failed result was reused until expiry, with details only for operators. A second batch recovered. Three simulated slow dependencies timed out with one active probe at a time and none left running. See `docs/38-Operational-Endpoints-Metrics-and-Readiness.md`. Results are shared within one lifespan only. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53222245555).

### 24.8 Expose dependency-level readiness policy

**Implementation / acceptance:** Declare required versus optional dependencies and report degraded state without silently marking required outages healthy.

**Reported issue:** [#51](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/51) — [Main][P2] Expose dependency-level readiness policy. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

All configured services currently participate in a single healthy boolean, including optional services.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/readiness.py#L33-L45

**Required verification:**

- Disable optional cache and required database independently; verify status and routing contract.
- Add regression tests and document behavior/configuration where applicable.
- Keep unrelated changes out of the PR; run component CI.

This is a static-review finding; reproduce and confirm scope before changing behavior. Do not treat the priority as a verified CVSS rating.

### 24.9 Add durable audit delivery mode

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#62](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/62) — [Main][P2] Add durable audit delivery mode. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Audit queue can drop entries under saturation or shutdown, which is insufficient for deployments requiring durable accountability.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/audit.py#L50-L148

**Required verification:**

- Simulate crash, unavailable audit database and replay; verify critical records survive without duplicates.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 24.10 Implement audit retention and export controls

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#63](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/63) — [Main][P2] Implement audit retention and export controls. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Audit storage needs a lifecycle to avoid unlimited growth and to meet operator retention obligations.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/audit.py

**Required verification:**

- Seed expired and protected records; verify cleanup, pagination and authorization.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 24.11 Bound Prometheus label growth across app generations

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#84](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/84) — [Main][P2] Bound Prometheus label growth across app generations. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Project labels persist in process metrics; repeatedly changing deployed project identities needs a lifecycle policy.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/framework/observability.py#L26-L62

**Required verification:**

- Repeatedly add/remove projects and verify series count remains bounded without removing live metrics.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

## 25.0 CLI developer workflow and doctor

**Priority:** P1. **Ownership / inspect:** framework/cli.py; framework/doctor.py; framework/config.py; forge.py; docs/22-CLI-and-Developer-Experience.md; tests/test_v04_cli_doctor_contract.py.

**Contract:** CLI and doctor operate on explicit roots and configured capabilities, using canonical schema/validation; installed tooling must work outside checkout.

**Dependencies:** 1, 5–6, 15, 28.

### 25.1 Qualify forge new/init/validate/schema

**Implementation / acceptance:** Clean temp working root, generated manifest/fragments/schema, no overwriting existing workspace or secrets.

### 25.2 Validate doctor production contract

**Implementation / acceptance:** Actionable config path and code, capability/readiness/security checks, nonzero exit on fatal findings and no secret values.

### 25.3 Qualify migrate and dev commands

**Implementation / acceptance:** Explicit operator effect, safe target root, development reload distinct production worker; help/exit status stable.

### 25.4 Maintain installed wheel CLI

**Implementation / acceptance:** Run outside checkout, no imports from repository root, schema resources and version metadata available.

### 25.5 Provide deterministic templates and docs

**Implementation / acceptance:** Minimal app config and recipes, keep exampleApps separate, no generated app content in main.

### 25.6 Qualify Windows Linux macOS command use

**Implementation / acceptance:** Path/quoting/env/install scripts and clean virtualenv, user-level by default, no hidden destructive setup.

## 26.0 TypeScript reference client and shared wire contract

**Priority:** P0. **Ownership / inspect:** clients/typescript/src/index.ts; clients/typescript/test/client.test.mjs; docs/12-Client-SDK-and-Plugins.md; docs/32-API-Semantics-and-HTTP-Contracts.md.

**Contract:** Main owns versioned wire and schema semantics; reference TS, Python SDK and Editor qualify against pinned server revisions without tree merges.

**Dependencies:** 3, 7, 9–11, 14, 20–23.

### 26.1 Own canonical API contract on main

**Implementation / acceptance:** Versioned route, method, status, request/response shapes, errors and capability matrix; clients consume rather than invent semantics.

### 26.2 Qualify TypeScript client paths/auth

**Implementation / acceptance:** Encoded segments, origin restrictions, credential boundaries, safe fetch/abort and typed responses; no raw arbitrary URL credentials.

### 26.3 Qualify pagination and batch compatibility

**Implementation / acceptance:** Offset/cursor contract and server bounds, no snapshot or idempotent batch promise; same fixtures for Python and TS.

### 26.4 Qualify Editor and Python SDK pairing

**Implementation / acceptance:** Pinned reviewed server commit and branch client tests, explicit old/new supported matrix; no branch tree merge.

### 26.5 Maintain contract fixtures

**Implementation / acceptance:** Synthetic multi-project CRUD, operation idempotency, conditional document saves, permissions, collaboration and errors; redacted deterministic data.

### 26.6 Document compatibility migration

**Implementation / acceptance:** Additive fields and unknown capabilities, breaking changes versioned and owner-approved; preserve previous v0.5.2 clients where supported.

### 26.7 Verify rolling compatibility of server and clients

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#87](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/87) — [Main][P2] Verify rolling compatibility of server and clients. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Independent main, Editor and SDK branches may be deployed at different times; suite versions alone do not establish wire compatibility.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/release/components-v0.5.2.json

**Required verification:**

- Run previous supported SDK and Editor contract fixtures against candidate server, and candidate SDK against previous server.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 26.8 Document branch contract

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** BRANCHES.md assigns runtime/CLI/schemas/TS to main; no current client qualification.

## 27.0 Performance and adaptive resource management

**Priority:** P1. **Ownership / inspect:** framework/cache.py; framework/runtime.py; framework/io_tasks.py; framework/protection.py; scripts/benchmark_latency.py; scripts/load_test.py; docs/performance.

**Contract:** Measure latency, throughput, resource lifetime and saturation by actual workload; only safe bounded offload/lazy/unload may change runtime resource policy.

**Dependencies:** 2–4, 5, 12–18, 24.

### 27.1 Establish real benchmark baseline

**Implementation / acceptance:** Exact SHA, CPU/RAM/OS/Python, worker count, DB and request corpus; warm/cold p50/p95/p99, throughput/error/RSS, no invented gains.

### 27.2 Separate I/O and CPU workload

**Implementation / acceptance:** Async DB/HTTP, bounded worker for file/CPU work, cancellation semantics and no blocking event loop; measure offload benefit.

### 27.3 Define lazy project resource activation

**Implementation / acceptance:** Only if safe and explicit, validate configuration before admission, bounded first-use initialization and readiness; no lazy bypass of required checks.

### 27.4 Evaluate inactive resource unloading

**Implementation / acceptance:** Retired generations and unused listeners/pools disposed after leases; no close active requests or lose durable state.

### 27.5 Choose adaptive strategy by evidence

**Implementation / acceptance:** Offloading/Unloading/Lazy/combined only where workload and ownership allow, conservative defaults, metrics and deterministic fallback.

### 27.6 Bound task and buffer memory

**Implementation / acceptance:** Per-request and global budgets, worker queue ceilings, backpressure and bounded serialization; profile actual RSS under concurrent load.

### 27.7 Record regression budget

**Implementation / acceptance:** Compare prior verified latency artifacts and current baseline independently; use failure/error rate and correctness as gates, not speed alone.

## 28.0 Deployment topology hosting and operations

**Priority:** P0. **Ownership / inspect:** Dockerfile; docker-compose.example.yml; deploy; passenger_wsgi.py; framework/wsgi.py; docs/43-Platform-and-Hosting-Matrix.md; docs/cPanelGuide.md.

**Contract:** Deployment mode and service supervisor own process/network/volume configuration; platform builds do not prove live ASGI, WSGI, OCI or cPanel behavior.

**Dependencies:** 2, 4, 5–6, 15, 24–25.

### 28.1 Qualify native ASGI deployment

**Implementation / acceptance:** Uvicorn worker lifecycle, explicit bind/proxy trust, nonroot where possible, config/secrets and health/metrics; separate deployment-specific readiness.

### 28.2 Qualify cPanel Passenger WSGI

**Implementation / acceptance:** Document cold start/timeout, WSGI limitations for streaming/realtime, app root and env ownership, no unsupported WebSocket claims.

### 28.3 Qualify OCI container and compose

**Implementation / acceptance:** Reproducible reviewed dependency layers, nonroot/volume paths, health and graceful stop; isolated test with DB/cache services.

### 28.4 Qualify Windows service and systemd

**Implementation / acceptance:** Explicit service account, working directory, environment, logs and stop/restart; no arbitrary system configuration mutation.

### 28.5 Plan multiworker and rolling deployment

**Implementation / acceptance:** Shared idempotency/cache/revocation and generation contract, no claim global atomic reload without coordination.

### 28.6 Document backup and recovery boundaries

**Implementation / acceptance:** Internal/business DB, media and config separately, credentials out of backup examples, operator-approved restore and tested recovery time.

### 28.7 Define supported platform matrix

**Implementation / acceptance:** Linux distro/architecture, Windows/macOS portable/frozen, cPanel/OCI capabilities; build not live deployment qualification.

### 28.8 Publish and exercise backup/restore procedures

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#88](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/88) — [Main][P1] Publish and exercise backup/restore procedures. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Database state, control-plane metadata and local media have different consistency boundaries; backup without restore verification risks data loss.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/docs/14-Operations-and-Production-Checklist.md

**Required verification:**

- Restore a populated test deployment and compare DB rows, attachment digests, permissions and configuration.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

**Verification evidence:** On `e744b4cca1b00847d4f7b058c14c084231d9f4bd` (Linux, CPython 3.12.14), `python -m pytest -q tests/test_v050_editor_collaboration.py` passed as part of a 50-test selection. `docs/14-Operations-and-Production-Checklist.md` — The quiesced SQLite restore fixture verified both databases, matched project and attachment digests and read the restored row with the original tree offline. Fresh login preserved project access and denied the other project. Cross-service and online recovery were not exercised. [Main CI passed](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53181881314).

## 29.0 Security threat model and dependency assurance

**Priority:** P0. **Ownership / inspect:** SECURITY.md; docs/25-Security-Threat-Model.md; docs/34-Senior-Engineering-Review-and-Release-Gates.md; .github/workflows/codeql.yml; pyproject.toml.

**Contract:** Threat model and dependency assurance are cross-cutting; resolve failed security audit with evidence and no bypass, preserve least privilege and private disclosure.

**Dependencies:** All groups; priority P0.

### 29.1 Maintain threat boundary inventory

**Implementation / acceptance:** Untrusted request/config/media/HTTP response vs trusted operator/hook, tenant/DB/cache/control plane; threat/mitigation/test and remaining risk.

### 29.2 Resolve current dependency audit failure

**Implementation / acceptance:** CI #121 Python 3.13 failed audit step; inspect actual Bandit/pip-audit output before changing pins or code, no suppression to green CI.

**Verification evidence:** Runs 49031687359 and 49166315320 reported PYSEC-2026-4403 through 4406 against orjson 3.13.0 with no listed fix. On 105acee7afe216d2ad118795c91c25fe00519945 plus framework/routers/project.py and dependency changes, Linux CPython 3.12.14 without orjson, pip check, Bandit -ll and pip-audit --local --skip-editable passed without exclusions. The HTTP router and roadmap suites passed 10 tests. The event route previously accepted NaN and now rejects it before publish. [Main CI 49395739408](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/49395739408) passed at 168f1c03590e4872690b69bb1fbfad449fd0817a. Python 3.13 job 152031698801 reported no known vulnerabilities and 433 tests passed, 17 skipped. This clears the observed audit failure only.

### 29.3 Validate dependency provenance

**Implementation / acceptance:** Immutable Actions SHAs, reviewed dependency ranges, vulnerability review and supported Python compatibility; verify updated pins and ranges from b774300 and 7ad4255 against each supported Python version.

### 29.4 Qualify parser and filesystem hardening

**Implementation / acceptance:** Malformed JSON, duplicate keys, path collisions, regex resource limits, symlinks and bounded inputs; deterministic offline regression.

### 29.5 Protect secret lifecycle

**Implementation / acceptance:** No real keys in fixtures/logs/metrics/config examples, secret rotation and least privilege, private security disclosure per SECURITY.md.

### 29.6 Maintain human review and AI disclosure

**Implementation / acceptance:** Follow CLA/AI_USAGE_POLICY, record material AI assistance and tests, maintainer review before official release; no provenance certification.

## 30.0 Cross-platform testing failure injection and CI

**Priority:** P0. **Ownership / inspect:** tests; .github/workflows/ci.yml; .github/workflows/server-builds.yml; scripts/check_critical_coverage.py; docs/23-Testing-CI-and-Reliability.md.

**Contract:** Tests distinguish synthetic behavior, real dependency, installed artifact, browser and platform evidence; exact SHA and ownership/manifest gates maintained.

**Dependencies:** All affected groups; gates 31.

### 30.1 Qualify Python support matrix

**Implementation / acceptance:** 3.10–3.14 unit/branch coverage, isolated installed wheel, no assumption later version support; check actual results.

### 30.2 Qualify real dependency integration

**Implementation / acceptance:** PostgreSQL Redis MongoDB isolated services, MySQL lane if documented/available; tests for cancellation, transaction and outage.

### 30.3 Qualify browser calling contract

**Implementation / acceptance:** Playwright real two-party fixture, permissions and errors; do not infer physical devices/remote networks from CI.

### 30.4 Maintain critical coverage gates

**Implementation / acceptance:** Per-module/branch thresholds and meaningful negative tests, no coverage inflation or disabled tests.

### 30.5 Verify source ownership and manifest

**Implementation / acceptance:** No Editor/SDK/examples in main, exact SHA-256 manifest and immutable workflows; regenerate on every source/docs change.

### 30.6 Preserve current baseline distinctions

**Implementation / acceptance:** Server builds #94 and CodeQL #175 succeeded at audit SHA; CI #121 failed, release gate skipped; no fresh run certified.

### 30.7 Test regression branches without merging

**Implementation / acceptance:** Compare PR fixtures against the target revision before integration. For #202 and #204 see 5.8 and 2.8. Retain the bounded service timeouts and typed configuration checks on main.

### 30.8 Add full dependency failure-injection release gate

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#89](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/89) — [Main][P2] Add full dependency failure-injection release gate. Issue priority [P2]; reproduce against current revision before implementation.

**Reported context / source:**

Unit tests alone cannot establish production recovery across SQL, Mongo, Redis and filesystem failures.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/tests/test_v04_reliability_edges.py

**Required verification:**

- Run dependency outage, restart and disk-full scenarios; assert recoverable service state and no leaked resources.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 30.9 Record historical platform and CodeQL runs

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** Actions #94 and #175 succeeded at audit SHA; CI #121 failed; no new execution.

## 31.0 Release provenance component suite and package storage

**Priority:** P0. **Ownership / inspect:** release/release.json; release/assets.json; release/components-v0.5.2.json; scripts/publish_release.py; scripts/publish_suite.py; scripts/validate_release_assets.py; scripts/check_manifest.py; RELEASE_CHECKLIST.md.

**Contract:** Official release coordinates component commits and artifact provenance without implicit publication, licensing or storage changes.

**Dependencies:** 26, 28–30.

### 31.1 Document existing release suite

**Implementation / acceptance:** v0.5.2 main stable designation and separate editor/python-library/exampleApps component tags; exact component SHAs manifest, no new publication authority.

### 31.2 Validate exact-candidate release gates

**Implementation / acceptance:** Matching branch SHA, CI/CodeQL/platform builds, approved publisher and artifact allowlist, checksum and draft verification; no stale workflow reuse.

### 31.3 Preserve component isolation

**Implementation / acceptance:** Server wheel/source/portable/OCI only from main, Editor installer and SDK wheel separate, examples separate; no merging trees.

### 31.4 Verify independent artifact inventory

**Implementation / acceptance:** Actual runtime dependencies and third-party notices, SBOM and signature/provenance, clean install checks; no legal certification by hash alone.

### 31.5 Qualify hybrid distribution proposal

**Implementation / acceptance:** PR #211 GitHub-first/R2 plan pending review; Worker download SHA-256, legacy URLs and signed package repository before any R2 removal.

### 31.6 Optimize package hosting safely

**Implementation / acceptance:** Measure storage/egress, immutable content dedup and versioned index, conditional atomic updates and rollback; never delete published assets without explicit authority.

### 31.7 Preserve actual license terms

**Implementation / acceptance:** LicenseRef-JAF-SASH-1.1 source available, not OSI; original material and third-party notices distinct, redistribution requires actual license/owner authority; no relicensing.

### 31.8 Separate release and deployment

**Implementation / acceptance:** No tag, release, PyPI/OCI/store upload, signing credential or production config change from this task; owner designates Official Release.

### 31.9 Enforce release artifact provenance

**Implementation / acceptance:** Reproduce and implement the linked issue scope.

**Reported issue:** [#86](https://github.com/YoungLionOrganization/JSON-API-Forge/issues/86) — [Main][P1] Enforce release artifact provenance. Issue priority [P1]; reproduce against current revision before implementation.

**Reported context / source:**

Multi-component publishing needs a verifiable link from every distributed artifact to its source commit and CI build.

Source: https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/scripts/publish_suite.py

**Required verification:**

- Supply an artifact from another commit and verify publication gate refuses it; verify a valid suite.
- Add focused regression coverage and document new behavior.
- Pass main CI with a reviewable, isolated PR.

Static review; confirm reproduction before changing behavior. Impact is engineering priority, not CVSS.

### 31.10 Record release and license metadata

**Implementation / acceptance:** Keep documentary fact distinct from runtime qualification.

**Baseline evidence only:** v0.5.2 published 2026-11-14; LICENSE-METADATA.json declares LicenseRef-JAF-SASH-1.1; no legal or release certification.

## 32.0 Future primitives and architecture governance

**Priority:** P2. **Ownership / inspect:** AGENTS.md; ROADMAP.md; BRANCHES.md; docs/06-Future-Features.md; docs/41-Known-Limits-and-Non-Goals.md; GOVERNANCE.md.

**Contract:** Stable requirements, compatibility, owner governance and non-goals constrain future primitives; no new release commitment or generic DSL.

**Dependencies:** All groups.

### 32.1 Maintain stable requirement IDs

**Implementation / acceptance:** Read preamble/leaf/ancestors/prerequisites, exact line ranges, parent status and issue map; never renumber or tick unverified feature.

### 32.2 Keep product boundaries explicit

**Implementation / acceptance:** main canonical runtime/CLI/schema/TS, Editor desktop, python-library client, exampleApps reference only; cross-component contract tests not tree copies.

### 32.3 Evaluate richer migration tooling

**Implementation / acceptance:** After schema safety and backup gates, explicit operator plan and supported dialects; no generic automatic destructive migration.

### 32.4 Evaluate generated SDK and OpenAPI tooling

**Implementation / acceptance:** Canonical API/schema and compatibility fixtures first, generation reproducibility and typed errors; no unsupported public endpoint claims.

### 32.5 Evaluate durable broker and object store

**Implementation / acceptance:** Explicit external providers with resource ownership, failure semantics and opt-in deployment; not general-purpose DSL or identity provider.

### 32.6 Define v1 readiness without commitment

**Implementation / acceptance:** Stable wire/config versioning, multiworker safety, security review, backup/restore, performance and verified installers/SDK; owner approves actual version/date.

### 32.7 Record evidence and decisions

**Implementation / acceptance:** Exact SHA/environment/command/outcome, distinguish source review, historical CI, live deployment and signed release; material AI assistance disclosed, human review pending.
