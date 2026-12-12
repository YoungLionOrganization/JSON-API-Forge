# JSON-API-Forge · architecture

Inspected [3ce2b29cc4](https://github.com/YoungLionOrganization/JSON-API-Forge/commit/3ce2b29cc4d1a876b5e5662052c148ad9721ffbf) on main. Read [agent rules](AGENTS.md) before editing. Use the IDs in the [roadmap](ROADMAP.md#verification-plan) to select the relevant section.

## System boundary

Validated JSON feeds project services and FastAPI route assembly. The application factory owns middleware and shared infrastructure. Business databases own resource effects.

**Local references** — [BRANCHES.md](BRANCHES.md), [AI_USAGE_POLICY.md](AI_USAGE_POLICY.md), [GOVERNANCE.md](GOVERNANCE.md), [docs/01-Architecture.md](docs/01-Architecture.md), [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md), [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

**Verification entry point** — Run the relevant pytest suites and scripts/check_manifest.py according to the release policy. Check the TypeScript client when contracts change.

Each section identifies the implementation or distribution surface and the behavior to preserve. The two checks are acceptance criteria. They do not certify the baseline.

## 1. Configuration and routing

[framework/config.py](framework/config.py) · [framework/routers/project.py](framework/routers/project.py)

Validated project prefixes determine which project receives a request. Ambiguous ordering can cross tenant boundaries.

### 1.1 Baseline

Resolve two overlapping prefixes to the longest matching project.

### 1.2 Boundary case

Reject malformed configuration before any route becomes available.

## 2. Runtime ownership

[framework/runtime.py](framework/runtime.py) · [framework/factory.py](framework/factory.py)

Process startup must unwind partially opened SQL, Mongo and cache resources.

### 2.1 Baseline

Start and close a synthetic project and account for every allocated service.

### 2.2 Boundary case

Fail the second service initialization and verify the first resource closes.

## 3. Write consistency

[framework/operations.py](framework/operations.py) · [framework/db.py](framework/db.py)

Protected SQL effects and their idempotency ledger share the business transaction. Internal metadata remains separate.

### 3.1 Baseline

Repeat a protected operation with one key and observe one committed effect.

### 3.2 Boundary case

Force rollback before commit and verify retry cannot see a false success.
