# Rate Limiting, Overload and High RPS

Rate limiting is token-bucket based. Principal-global identity avoids unbounded raw-path cardinality; optional route budgets use normalized route identity. Pre-auth IP budgets reduce credential-guessing/request floods before expensive auth work.

The memory limiter assigns individual buckets until `memory_max_buckets` is full. Further identities share a budget only within the same project runtime, scope, request limit, window and effective burst. Scopes separate pre-authentication, global requests, each route method and template, and each WebSocket message channel. Clients sharing one overflow policy compete in arrival order.

Up to 128 live overflow policies can coexist. An additional policy receives HTTP 503 with a Retry-After hint for the next cleanup. No existing policy loses tokens or has its debt reset. An exhausted token budget still returns 429. Cleanup reclaims idle buckets only after both the idle period and a full refill interval. Redis uses the existing per-identity keys and atomic token buckets with Redis server time.

Concurrency gates bound in-flight work. Depending on configuration they reject immediately or wait for a short bounded interval, returning 503 when saturated. Rate/concurrency limits protect capacity but cannot compensate for unindexed queries or undersized database pools.
