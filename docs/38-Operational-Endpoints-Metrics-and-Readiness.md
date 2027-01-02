# Operational Endpoints, Metrics and Readiness

Forge exposes process health, readiness and optional Prometheus metrics. Health should stay cheap. Readiness may check internal DB and project services and can return a degraded/unavailable result when dependencies fail.

Detailed readiness and metrics reveal process/dependency information and are protected by the operator credential when configured. Do not reuse a project API key as the process-operator boundary.

Metrics include request counts/latency plus audit queue/drop/write-failure signals where Prometheus support is available. Monitor trends, not only whether `/health` returns 200.

Concurrent `/ready` calls share one batch of dependency probes per app lifespan.
`READINESS_CACHE_SECONDS` sets how long to reuse a completed batch, including a
degraded result (default 0.5 seconds, range 0–5). Zero disables reuse after
completion. Probe time is additional to that interval. A disconnected caller
does not cancel probes for other callers. Shutdown drains pending probes before
disposing services. Each request still checks operator access separately.

## Project readiness policy

All configured dependencies are required by default. A project that can
serve traffic without its cache or realtime service can list one or both
as optional in its configuration.

```json
{
  "protection": {
    "readiness_optional_services": ["cache"]
  }
}
```

| Probe result across all projects | HTTP status for `/ready` | Public status |
| --- | --- | --- |
| All checks succeed | 200 | `ready` |
| Only optional services fail | 200 | `degraded` |
| Any required dependency fails, a project is unavailable or configuration has errors | 503 | `degraded` |

Use the HTTP status for load balancer admission. Alert on degraded status
even when traffic can continue. Operator reports include the optional
service names for each project that opts in. SQL, MongoDB and the rate
limiter always affect readiness. This setting does not change startup
requirements, request routing, cache fallback, limiter failure policy or
the shallow `/health` check.
