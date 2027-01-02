# Example applications goal · reproduce all 25 projects

A developer should be able to install one project into a clean Forge
workspace and run it without copying another component's source into this
branch. The [server roadmap](https://github.com/YoungLionOrganization/JSON-API-Forge/blob/main/ROADMAP.md)
defines the scope in 25.5, 31.2–31.4 and 32.2. The
[examples checklist](RELEASE_CHECKLIST.md) defines the platform and package checks.

| Step | Check | Expected result |
| --- | --- | --- |
| Catalog | Run `python scripts/generate_example_catalog.py --check` and count the directories in `app/`. | All generated projects match the catalog. The full collection contains 25 projects. |
| Install | Run `python -m unittest discover -s scripts -p 'test_*.py'` and install TaskBoard on Linux and Windows. | A clean copy matches the source. An existing destination remains intact. |
| Runtime | Use the [workflow](.github/workflows/example-apps.yml) with separate pinned server and SDK checkouts. Copy only the example projects into the disposable server workspace. Run init, validate, doctor and the smoke script there. | All 25 pass. Check cursor completeness, scoped permissions, failed batch rollback and the async SDK recipe. |
| Package | Run `python scripts/check_manifest.py`. Build two ZIPs outside the checkout using `scripts/build-example-bundle.py` and compare bytes and internal checksums. | Both archives match and exclude private runtime files. |

## Verification to carry forward

The Linux CPython 3.12.14 run used these three revisions.

| Component | Revision |
| --- | --- |
| Examples | `ab17f98c70abc24b843b25eaaa7083535ee7fba3` |
| Server | `e9d66aade085c4df3beaf1d70a8a9478132b0056` |
| Python SDK | `5df1545ed328cc8915be6f0457426b107a6a5d11` |

The catalog check verified 20 generated projects. In a clean server archive
with all 25 projects and the SDK source on the import path,
`python forge.py init`, `python forge.py validate`, `python forge.py doctor`
and `scripts/smoke-example-apps.py` passed. This included batch rollback,
cursor traversal, asynchronous SDK calls, realtime events and media.

The tooling suite passed 17 tests. Linux skipped two Windows junction tests
and one PowerShell installer test. Two independent ZIP builds matched
byte for byte and all 233 internal file digests matched `SHA256SUMS`.
The archive SHA-256 was
`acedb427d0feaa272d1de13c05b03d1760b8aef116328cbae6c5ebe41a8181fc`.

[Hosted run 53179357684](https://github.com/YoungLionOrganization/JSON-API-Forge/actions/runs/53179357684)
passed the Linux and Windows installers and Python 3.10–3.14 runtime jobs
with the workflow's pinned dependencies. For the next release, repeat the
platform matrix with the reviewed candidate revisions and compare the
installed SDK wheel against the source run above.
