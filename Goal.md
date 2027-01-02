# Server goal · isolate projects from configuration through shutdown

Start with [the main roadmap](ROADMAP.md) and the matching acceptance
criteria in [the architecture](ARCHITECTURE.md). Each row below describes
one decision to verify. The roadmap records completion.

| Order | Roadmap IDs | Evidence to collect |
| --- | --- | --- |
| 1 | 1.2, 1.3, 1.8 | Keep the route ownership regression suite green. Verify that strict validation and reload handle unknown fields, references and merged fragment order consistently. Compare generated schemas with the checked-in versions. |
| 2 | 2.4, 2.8, 5.8, 30.2 | Repeat the cancellation and shared-table fixtures with real backends. A failed project must leave no partial DDL or owned connections. A borrowed runtime must still serve its original owner. |
| 3 | 3.1–3.4, 4.2–4.4 | Interrupt a mutation around commit and reload while a request is active. Check the business row, ledger and generation before retrying. |
| 4 | 26.2–26.4, 29.3, 30.1–30.5 | Verify both clients against the same server revision. Check dependency pins, audit results, coverage and platform jobs for the candidate. |

## First checks

Run `python -m pytest -q tests/test_config*.py tests/test_declared_schemas.py tests/test_project_prefixes.py tests/test_v051_reload.py tests/test_v04_project_router_http.py`.
For a rejected edit, compare responses on the old and proposed paths and
check that independent project updates still apply. For startup and rollback
see [the test guide](docs/23-Testing-CI-and-Reliability.md) and
[the schema contract](docs/30-Database-Schema-Lifecycle-and-Migrations.md).
Run `npm ci --prefix clients/typescript --ignore-scripts`, then
`npm run typecheck --prefix clients/typescript` and `npm test --prefix clients/typescript`
after client changes.

## Remaining release check

For 31.9 (#86), start from `1d6cafa1f462aaf8c24107e378264df79ea5fe4a`.
The local publication tests reject a wrong source revision or build run
before writing any draft. Recheck a full set of real component artifacts
against the trusted workflow and source revision without publishing.
Keep the release gate open until provenance is verified for every artifact.

## Handoff

Follow [the evidence rules](AGENTS.md). Record the SHA, fixture, command,
outcome and remaining gaps under the relevant ID. Keep SQLite results
separate from live service tests. Refresh the roadmap links and manifest
in the same commit as the change. Distribution work remains subject to
31.2–31.6 and the [release checklist](RELEASE_CHECKLIST.md).
