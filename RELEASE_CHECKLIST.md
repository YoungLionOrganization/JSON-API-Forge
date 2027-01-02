# Release Checklist — v0.5.2

This checklist is for the Project Owner and authorized maintainers of the canonical repository.

## Version and source
- [ ] `VERSION`, `pyproject.toml`, server Python/TypeScript metadata, `CITATION.cff`, `CHANGELOG.md`, `README.md` and `RELEASE.md` identify v0.5.2 where current-version metadata is intended.
- [ ] `main` has an empty `app/`; a temporary `forge new` project validates successfully.
- [ ] `forge doctor` reports no errors.
- [ ] `forge doctor --production` is exercised with representative production secrets supplied outside Git.
- [ ] `forge schema` creates no schema drift.
- [ ] `python -m compileall -q framework app tests scripts` succeeds.
- [ ] `python scripts/check_manifest.py` succeeds from the tracked release tree.
- [ ] `main` contains no Editor, Python SDK or example-app source/workflows; each specialized branch passes its ownership preflight.

## Tests and build gates
- [ ] Python 3.10/3.11/3.12/3.13/3.14 jobs are green.
- [ ] Aggregate branch-aware coverage and high-risk per-module coverage gates pass.
- [ ] PostgreSQL transaction/idempotency and migration tests pass against PostgreSQL 17.
- [ ] Redis distributed limiter/event tests pass against Redis 8.
- [ ] Mongo CRUD/tenant isolation tests pass against MongoDB 8.
- [ ] TypeScript reference client type-checks on Node 22 / TypeScript 7.
- [ ] Wheel/sdist build succeeds.
- [ ] Docker image builds.
- [ ] CodeQL is not red.
- [ ] No official tag is published while required CI is red.

## Security / hygiene
- [ ] No `.env`, credentials, keys, DBs, logs, local media, caches, coverage output, build output or `__pycache__` exists in the release tree.
- [ ] `.env.example` contains no usable secret.
- [ ] Bootstrap, delegation, JWT/JWKS, tenant/owner policies, proxy trust, rate limits, idempotency and public endpoints are reviewed.
- [ ] Editor API remains disabled by default; setup/legacy secrets, invitation authority snapshots, request IDs, WebSocket ticket transport, TLS/IP/project/write/graph policies and the 1 MiB WebSocket ceiling are regression-tested.
- [ ] Native plugin hashes, explicit approvals and Forge catalog bounds are reviewed; no workflow auto-enables native code.
- [ ] Docs do not overclaim exactly-once external delivery, durable realtime, object-storage support or attacker-safe arbitrary SQL.
- [ ] `LICENSE`, notices, ownership and contributor documents are present.
- [ ] Dependency/security alerts are reviewed.

## Publish
- [ ] Review compatibility changes and the local latency report; do not treat local timings as a production hosting guarantee.
- [ ] Merge the reviewed v0.5.2 server tree to `main`.
- [ ] Wait for the latest successful main-push CI, CodeQL and platform-build attempts on that exact SHA.
- [ ] Inspect all four prepared drafts and run the combined publisher with `component: all`, `mode: validate`.
- [ ] Let the publisher create the lightweight tag for that SHA; do not pre-create an annotated tag.
- [ ] Select `component: all`, `mode: publish` after the review described in `PUBLISH.md`.

## Server publisher
- [ ] `validate` succeeds for the exact reviewed main SHA and latest workflow attempts.
- [ ] Draft contains every server archive and checksum, plus verified `release-build.json`.
- [ ] Remote digests match and existing Editor/SDK releases are untouched.
- [ ] `publish` is explicitly selected only after reviewing the draft.

## Independent components

Editor, Python SDK and example applications keep their own branch/version/test/release processes. Their checks are required when releasing those components, not proof of this server-only artifact. This publisher does not merge branches or modify their assets.

## Combined publication

- [ ] The reviewed component plan matches all four source commits, workflow attempts and remote draft asset hashes.
- [ ] Confirm each validation run comes from that component's packaging workflow. The release proof must match its source commit, build run, attempt and asset digests. Historical server proofs can omit the branch. The push gate must still identify `main`.
- [ ] Verify signed checksums or build attestations independently. The suite's digest and workflow checks alone do not authenticate the publisher.
- [ ] Controller CI and CodeQL pass on the workflow commit used for publication.
- [ ] Copy/paste whitespace, preflight-before-write, tag/proof/digest tampering and partial publication recovery tests pass.
- [ ] `all / validate` succeeds in Actions; source SHA input is optional.
