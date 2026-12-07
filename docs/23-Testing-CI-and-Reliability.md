# Testing, CI and Reliability

The release pipeline combines unit/component tests, integration tests and build checks. Aggregate branch coverage is not enough: high-risk modules have separate coverage floors so authentication, transactions, lifecycle, backpressure and route assembly cannot disappear inside a large overall percentage.

GitHub CI targets Python 3.10–3.14. The live integration job runs PostgreSQL 17, Redis 8 and MongoDB 8.0.38. The MongoDB image is pinned by digest and includes the Ubuntu kernel compatibility update introduced in MongoDB 8.0.37. TypeScript is checked on Node 22. Docker build and CodeQL are separate gates. Tag releases require the core jobs to pass. The Python 3.13 job audits installed dependencies, including Portalocker, which supports the full Python matrix.

v0.4.1 adds `scripts/check_manifest.py`: every tracked release file (except the manifest itself) must be represented in `MANIFEST.sha256`, every manifest path must exist, and every hash must match. This specifically prevents a repeat of the v0.4.0 legacy-files-vs-manifest drift.

Tests should include success, denial, malformed input, rollback, retry, concurrency, cleanup and resource-limit behavior—not only happy paths.

Runtime startup cancellation drains the partially initialized project and releases previously acquired runtime leases, retaining unrelated owners of borrowed runtimes. Asynchronous cleanup is shielded from repeated caller cancellation and continues after an individual service cleanup failure. SQL and Mongo builders own their resources until returning a registry; SQL partial-engine rollback is independently covered by the registry cancellation tests.
