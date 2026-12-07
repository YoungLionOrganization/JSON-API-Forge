# Security and Request Protection

Request protection includes trusted host validation, IP allow/deny rules, trusted proxy CIDRs, HTTPS requirements, pre-auth and principal rate limits, request timeouts, concurrency saturation handling and streaming body-size enforcement.

Forwarded IP/protocol headers are ignored unless the immediate peer is inside a configured trusted proxy CIDR. This prevents arbitrary clients from spoofing `X-Forwarded-For` or `X-Forwarded-Proto` into authorization/protection decisions.

The ASGI body limiter counts received chunks and does not trust `Content-Length` alone. A misleading or absent length therefore cannot bypass the configured body limit.

In-memory concurrency/rate-limit state is worker-local; use Redis for distributed rate limiting. A bounded overflow policy prevents high-cardinality identities from forcing unbounded in-memory bucket growth.

When `reject_when_saturated` is false, the pending concurrency queue is bounded to `max_concurrent_requests` per project runtime, in addition to the active limit. Excess arrivals receive 503 with Retry-After; queued callers receive slots in FIFO order and remain subject to `max_queue_wait_seconds`. Cancellation and timeout return any reserved slot. The low-cardinality `json_api_forge_concurrency_rejections_total` metric distinguishes `active_limit`, `queue_full` and `queue_timeout`.
