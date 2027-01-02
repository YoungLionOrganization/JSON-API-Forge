# Python SDK goal · bound responses and preserve session identity

Use the [SDK roadmap](ROADMAP.md) for completion status and
[the public contract](PYTHON_LIBRARY.md) for caller-visible behavior.
Apply each case to both synchronous and asynchronous clients.

| Roadmap IDs | Test case | Acceptance |
| --- | --- | --- |
| 1.1, 26.3, 26.7 (#139) | Install the wheel in a clean environment outside the repository. Test the minimum and newest supported HTTPX releases. | Imports work without the server or optional adapters. The same transport contract passes on both versions. |
| 6.7 (#105) | Pass an invalid byte count, then use the exact ceiling and exceed it by one byte. | Invalid configuration makes zero requests. A response over budget raises the typed size error. An explicit attachment limit can exceed the JSON limit. |
| 16.7 (#130), 16.8 | Start with an active session. Return malformed credentials, a valid login and a delayed failure from the old session. | Only a validated response replaces credentials. A stale failure cannot clear the replacement or expose its token. |
| 7.2–7.6, 14.7 (#94) | Simulate a lost response after a write and failover to a different idempotency store. | No unsafe replay occurs. All permitted attempts share one time budget and request identity. |

## Next attachment checks

Repeat the [metadata contract](ARCHITECTURE.md#215-verify-server-integrity-metadata)
when attachment listings change. Keep the selected ID, size and digest
together. Repeat the [cancellation check](ARCHITECTURE.md#216-qualify-async-cancellation-and-cleanup)
on the oldest supported Python and with both HTTPX versions.

For 21.2 and 21.3, record which platforms can pin the selected directory
through publication. Check an existing destination and a new file that
appears after the response starts. Exercise both overwrite policies.
Document the behavior of symlinks and Windows junctions separately.

Run `python -m pytest -q tests/test_download_destination.py tests/test_async_attachment_io.py tests/test_response_budget.py`.
Include `tests/test_streaming_get.py` for the incremental memory check.
Repeat with a real download server and record process memory separately
from the synthetic transport's Python allocation measurement.

## Checks and handoff

Run `python -m pytest -q tests/test_response_budget.py tests/test_python_control_plane.py tests/test_session_adoption.py`
before the full `python -m pytest -q --cov=json_api_forge` suite. For
6.7 and 16.7 use the mock responses to observe request counts and
credential transitions. For 27.1–27.4 record the SDK and server SHAs,
installed wheel, Python version, OS and hosted job results independently.

If a platform job is waiting, keep the corresponding check open.
Follow [the branch instructions](AGENTS.md) to update evidence in
[the architecture](ARCHITECTURE.md), refresh links and verify the manifest.
