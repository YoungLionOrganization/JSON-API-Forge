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

With examples `ac62e1d`, server `90a837f` and SDK `6a631a8` on Linux
CPython 3.12.14, the catalog check verified 20 generated projects.
The installer and release tool suite ran 20 tests with three skips.
A clean server copy passed `python forge.py init`, `validate`, `doctor`
and `scripts/smoke-example-apps.py` for all 25 projects.

Next, repeat with the latest reviewed revisions. Record the three SHAs,
Python and OS versions, skipped checks and archive digests. Collect native
Windows installer evidence and the remaining Python versions before release.
