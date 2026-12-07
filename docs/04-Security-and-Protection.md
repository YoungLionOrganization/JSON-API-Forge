# Security and Request Protection

Request protection includes trusted host validation, IP allow/deny rules, trusted proxy CIDRs, HTTPS requirements, pre-auth and principal rate limits, request timeouts, concurrency saturation handling and streaming body-size enforcement.

Forwarded IP/protocol headers are ignored unless the immediate peer is inside a configured trusted proxy CIDR. This prevents arbitrary clients from spoofing `X-Forwarded-For` or `X-Forwarded-Proto` into authorization/protection decisions.

The ASGI body limiter counts received chunks and does not trust `Content-Length` alone. A misleading or absent length therefore cannot bypass the configured body limit.

In-memory concurrency/rate-limit state is worker-local; use Redis for distributed rate limiting. A bounded overflow policy prevents high-cardinality identities from forcing unbounded in-memory bucket growth.

At the ASGI boundary, the limiter rejects repeated Content-Length fields (even when identical), comma-separated or non-decimal lengths, lengths over 19 digits, Content-Length combined with Transfer-Encoding, and unsupported or repeated Transfer-Encoding fields. HTTP/1.1 single chunked encoding is accepted when exposed by the server. Framing validation runs even without a configured body-size limit. The reverse proxy and ASGI server must independently reject malformed or ambiguous wire-level framing, normalize transfer decoding, and enforce connection-level limits; middleware cannot inspect bytes that were removed before the ASGI scope was created.
