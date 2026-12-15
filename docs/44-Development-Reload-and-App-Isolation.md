# Application reload and failure isolation

Version 0.5.1 watches declarative app configuration without closing the ASGI listener.
The source entrypoint (`main:app`), `forge dev`, and the standalone server use
`framework.reload:create_live_app`. Embedded callers can still use
`framework.factory.create_app` for a fixed configuration snapshot.

## JSON updates

Adding, editing, disabling or removing an app manifest, or changing numbered
`config/*.json` fragments, schedules a debounced reload. App environment values
are re-read from the deployment root `.env`; process-wide settings and Python
hooks still require a worker restart. `forge dev --reload` enables the separate
Uvicorn Python-hook reloader. `--no-reload` disables that Python reloader.

`APPS_AUTO_RELOAD=false` disables JSON watching. The default polling interval is
one second (`APPS_RELOAD_INTERVAL_SECONDS`), followed by a stable half-second
window (`APPS_RELOAD_DEBOUNCE_SECONDS`). Files under data/media and database files
are not watched. JSON configuration is limited to 2 MiB per file and 256 fragments
per app. Publish configuration files atomically to avoid intermediate states.

A candidate route table and runtime are built before one atomic switch. Unchanged
apps keep their existing services. Active requests retain their original
generation through cleanup. At most two old generations may drain at once.

After `APPS_RELOAD_DRAIN_SECONDS` (default 60, positive and at most 86400),
retirement requests cooperative cancellation of accepted WebSockets and HTTP
streams that have sent a non-final chunk without Content-Length. Clients may
need to reconnect. Fixed-length responses and ordinary pending handlers
continue. A handler that ignores cancellation can still delay a reload.
The runtime waits for request cleanup before disposing shared services.
The stage histogram records drain time under `global` / `reload_drain` and
the grace-expiry log includes request and stream counts.
A retired lifespan cleanup failure logs the exception type and releases its slot.
The watcher continues processing edits. Check failed driver cleanup separately.

Malformed edits and runtime startup failures retain the affected app's last valid
configuration. Other valid changes can proceed. On initial startup every app
participating in an overlapping API prefix or duplicate slug is quarantined;
no directory ordering decides which app receives another app's traffic. Reload
rejects ownership conflicts that cannot safely retain the current identities.
Duplicate generated routes and operation IDs are rejected before publication.

After a connection failure, timeout or SQLAlchemy operational error during reload,
the watcher retries the same file signature up to three times. It waits at least
1, 2 and 4 seconds between attempts. Polling and busy generations can delay a retry.
A new edit starts a fresh budget. Validation failures wait for another edit.
With watching disabled, callers must invoke `reload_now()` after each delay.
`ReloadingForge.last_attempt` exposes the monotonic start time of the last attempt
and `last_error` records the transient exception type until recovery.

Once shutdown begins, the live app rejects new HTTP requests with 503 and
closes incoming WebSockets with code 1001. Reloads cannot publish a new
generation during shutdown. Existing streams get the same drain grace period.
Ordinary requests retain their services until they finish.

## Health and deployment

`/health` is process liveness. `/ready` returns 503 when an app is unavailable,
configuration is malformed, or there are no active apps. Operator-authorized
readiness includes app names and exception types, never configuration secrets.
`forge validate` and `forge doctor` remain strict deployment checks.

Global security configuration and the internal identity database remain shared
dependencies. Native crashes, process exits and untrusted Python hooks require
separate OS processes or containers for isolation. App directories and storage
parents must be controlled by trusted operators. For multiple ASGI workers, each
worker independently observes files; use a restart or deployment rollout when a
change must become active across all workers simultaneously.

Data writes and media uploads publish complete files atomically. On platforms
supporting descriptor-relative paths, filesystem operations reject symlink parents
during traversal. A configuration reload does not make arbitrary Python safe.
