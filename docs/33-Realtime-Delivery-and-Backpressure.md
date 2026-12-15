# Realtime Delivery and Backpressure

SSE/WebSocket channels are best-effort fanout. Memory mode is local to one process. Redis mode enables cross-instance pub/sub but still does not provide durable replay, ordering guarantees across arbitrary failures, or consumer acknowledgements like a real broker.

Each subscription/connection has bounded queue/connection settings. Slow clients must not create unbounded process memory. A channel may choose a smaller `max_message_bytes`, but configuration cannot exceed the process-wide 1 MiB WebSocket protocol ceiling. Message size is checked before JSON parsing where Forge parses signaling, and message-rate limits apply after connection establishment in addition to handshake/request protection.

Use a durable broker/outbox when losing a notification is unacceptable.

SSE heartbeats leave the current subscription open. Each stream waits for one
event at a time across idle intervals and cancels that wait on disconnect.

Redis channels share a listener across SSE and WebSocket consumers. Pending
connections and publishes retain the listener until they finish. The last
disconnect cancels the listener and waits for Redis cleanup. A publisher can
leave one asynchronous cleanup in progress per hub. Later publishers wait for
their own cleanup while that slot is occupied. Hub shutdown drains both active
and retiring listeners.

`REALTIME_SEND_TIMEOUT_SECONDS` limits each WebSocket event send (default 10
seconds, positive and at most 300). On timeout the sender requests close with
code 1013 and allows one more interval for that handshake. The connection slot
is released when the sender exits. The ASGI transport must honor cancellation.
