# Rate Limiting, Overload and High RPS

Rate limiting is token-bucket based. Principal-global identity avoids unbounded raw-path cardinality; optional route budgets use normalized route identity. Pre-auth IP budgets reduce credential-guessing/request floods before expensive auth work.

The memory limiter assigns individual buckets until `memory_max_buckets` is full. Further identities share a budget only within the same project runtime, scope, request limit, window and effective burst. Scopes separate pre-authentication, global requests, each route method and template, and each WebSocket message channel. Clients sharing one overflow policy compete in arrival order.

Up to 128 live overflow policies can coexist. An additional policy receives HTTP 503 with a Retry-After hint for the next cleanup. No existing policy loses tokens or has its debt reset. An exhausted token budget still returns 429. Cleanup reclaims idle buckets only after both the idle period and a full refill interval. Redis uses the existing per-identity keys and atomic token buckets with Redis server time.

By default, a limiter backend error blocks the request. HTTP returns 503 with `Retry-After: 1`. The event WebSocket rejects the handshake or closes an established connection with code 1008 before publishing the message. Setting `rate_limit.fail_open` to true logs the backend failure and continues without enforcing the failed check. Successful quota decisions still apply, including 429 responses. The same policy covers pre-authentication, principal and route or channel limits.

The Redis limiter gives each quota check and readiness ping one second, including connection setup. A lost reply can mean the server has already charged a token. The client does not replay that script. Later checks use the connection pool to reconnect without restarting the application. The next readiness probe reports `rate_limit` as unhealthy if PING fails, even in fail-open mode. A successful PING checks reachability only. Redis persistence determines whether quotas survive a server restart.

Concurrency gates bound in-flight work. Depending on configuration they reject immediately or wait for a short bounded interval, returning 503 when saturated. Rate/concurrency limits protect capacity but cannot compensate for unindexed queries or undersized database pools.
