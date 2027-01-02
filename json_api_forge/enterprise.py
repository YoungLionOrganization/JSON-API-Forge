from __future__ import annotations

import asyncio
import hashlib
import re
import threading
import time
import uuid
from collections.abc import Awaitable, Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum
from itertools import islice
from typing import Any, Generic, TypeGuard, TypeVar

import httpx

from ._deadline import ClusterBudget, validate_timeout
from ._io import wait_owned
from .client import (
    AsyncForgeClient,
    ForgeClient,
    _operation_snapshot,
    _relative_path,
    _route,
    _segment,
    _transient_transport_error,
    _validate_credentials,
)
from .errors import ClusterAttempt, ForgeClusterUnavailable, ForgeDuplicateJSONMemberError, ForgeHTTPError, ForgeTransportError
from .models import ForgeResponse
from .options import SAFE_READ_METHODS

T = TypeVar("T")


class RoutingStrategy(str, Enum):
    # Preserve StrEnum wire/format behavior on Python 3.10 as well.
    __str__ = str.__str__
    __format__ = str.__format__

    ROUND_ROBIN = "round_robin"
    RENDEZVOUS = "rendezvous"


def _validate_domain(domain: str) -> None:
    if not isinstance(domain, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", domain):
        raise ValueError("Invalid shared_idempotency_domain")


@dataclass(frozen=True, slots=True)
class ForgeEndpoint:
    name: str
    base_url: str
    api_key: str | None = field(default=None, repr=False)
    weight: int = 1
    allow_insecure_http: bool = False
    shared_idempotency_domain: str | None = None
    bearer_token: str | None = field(default=None, repr=False, kw_only=True)

    def __post_init__(self) -> None:
        _validate_credentials(self.api_key, self.bearer_token)
        if self.shared_idempotency_domain is not None:
            _validate_domain(self.shared_idempotency_domain)
        if not self.name or len(self.name) > 64 or any(character in self.name for character in "\r\n\0"):
            raise ValueError("endpoint name is invalid")
        if type(self.weight) is not int or not 1 <= self.weight <= 100:
            raise ValueError("endpoint weight must be between 1 and 100")


@dataclass(frozen=True, slots=True)
class CircuitBreakerPolicy:
    failure_threshold: int = 3
    recovery_seconds: float = 15.0

    def __post_init__(self) -> None:
        if type(self.failure_threshold) is not int or not 1 <= self.failure_threshold <= 100:
            raise ValueError("failure_threshold must be between 1 and 100")
        if not 0 <= self.recovery_seconds <= 3600:
            raise ValueError("recovery_seconds must be between 0 and 3600")


@dataclass(slots=True)
class _EndpointState:
    failures: int = 0
    opened_at: float | None = None
    generation: int = 0
    probing: bool = False
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def _ready(self, policy: CircuitBreakerPolicy) -> bool:
        return self.opened_at is None or (not self.probing and time.monotonic() - self.opened_at >= policy.recovery_seconds)

    def available(self, policy: CircuitBreakerPolicy) -> bool:
        with self.lock:
            return self._ready(policy)

    def admit(self, policy: CircuitBreakerPolicy) -> int | None:
        # Routing is only a snapshot. Claim the probe immediately before I/O.
        with self.lock:
            if not self._ready(policy):
                return None
            self.probing = self.opened_at is not None
            return self.generation

    def finish(self, generation: int, policy: CircuitBreakerPolicy, *, success: bool | None) -> None:
        with self.lock:
            if generation != self.generation:
                return
            self.probing = False
            if success is None:
                return
            if success:
                self.failures = 0
                if self.opened_at is not None:
                    self.opened_at = None
                    self.generation += 1
            else:
                self.failures += 1
                if self.failures >= policy.failure_threshold:
                    self.opened_at = time.monotonic()
                    self.generation += 1


@dataclass(frozen=True, slots=True)
class BulkResult(Generic[T]):
    index: int
    value: T | None = None
    error: Exception | None = None

    @property
    def succeeded(self) -> bool:
        return self.error is None


def _retryable(error: Exception) -> TypeGuard[ForgeHTTPError | ForgeTransportError]:
    if isinstance(error, ForgeTransportError):
        return _transient_transport_error(error.__cause__)
    return (
        isinstance(error, ForgeHTTPError) and not isinstance(error, ForgeDuplicateJSONMemberError) and error.status_code in (502, 503, 504)
    )


def _summary(index: int, error: ForgeHTTPError | ForgeTransportError) -> ClusterAttempt:
    if isinstance(error, ForgeHTTPError):
        return ClusterAttempt(index, "http", error.status_code)
    return ClusterAttempt(index, "timeout" if isinstance(error.__cause__, httpx.TimeoutException) else "transport")


def _unavailable(failures: list[ClusterAttempt], limited: bool) -> ForgeClusterUnavailable:
    # Never interpolate server-controlled text or endpoint labels into logs.
    parts = [
        f"endpoint[{item.endpoint_index}] " + (f"HTTP {item.status_code}" if item.kind == "http" else item.kind) for item in failures[:16]
    ]
    if len(failures) > 16:
        parts.append(f"{len(failures) - 16} more")
    if limited:
        parts.append("cluster attempt limit reached")
    detail = "; ".join(parts) or "all endpoint circuits are open"
    return ForgeClusterUnavailable(
        f"No Forge cluster endpoint completed the request: {detail}",
        attempts=tuple(failures),
        reason="attempt_limit" if limited else "exhausted" if failures else "circuits_open",
    )


def _failover_plan(
    endpoints: Sequence[ForgeEndpoint], candidates: list[ForgeEndpoint], method: str, path: str, domain: str | None, options: dict[str, Any]
) -> tuple[list[ForgeEndpoint], bool]:
    if options.get("request_id") is None:
        options["request_id"] = str(uuid.uuid4())
    if domain is None:
        return candidates, method.upper() in SAFE_READ_METHODS and options.get("files") is None
    _validate_domain(domain)
    if not any(endpoint.shared_idempotency_domain == domain for endpoint in endpoints):
        raise ValueError("Unknown shared_idempotency_domain")
    if options.get("retry_idempotent_operation") is not True or options.get("files") is not None:
        raise ValueError("Shared-domain failover requires explicit transactional RPC replay")
    if not options["request_id"]:
        raise ValueError("Shared-domain failover requires a stable request_id")
    # Keep the same command even if the caller mutates its input after dispatch.
    options["json_body"] = _operation_snapshot(
        method.upper(), _relative_path(path), options.get("idempotency_key"), options.get("json_body"), True
    )
    if options.get("params") is not None:
        options["params"] = deepcopy(options["params"])
    if options.get("headers") is not None:
        options["headers"] = dict(options["headers"])
    matching = [endpoint for endpoint in candidates if endpoint.shared_idempotency_domain == domain]
    return matching, len(matching) > 1


def _bounded_values(values: Iterable[T], maximum: int) -> list[T]:
    if type(maximum) is not int or not 1 <= maximum <= 100_000:
        raise ValueError("max_items must be between 1 and 100000")
    result = list(islice(values, maximum + 1))
    if len(result) > maximum:
        raise ValueError(f"bulk input exceeds max_items={maximum}")
    return result


async def _cancel_and_drain(tasks: Iterable[asyncio.Task[Any]]) -> None:
    owned = tuple(tasks)
    for task in owned:
        if not task.done():
            task.cancel()
    await wait_owned(asyncio.gather(*owned, return_exceptions=True))


async def _gather_owned(tasks: Sequence[asyncio.Task[T]]) -> list[T]:
    try:
        return list(await asyncio.gather(*tasks))
    except BaseException:
        # A cancelled item makes gather return before its siblings finish.
        # Cancel once, then shield/drain cleanup even if the caller cancels again.
        await _cancel_and_drain(tasks)
        raise


def _close_sync_clients(clients: Iterable[ForgeClient]) -> Exception | None:
    first_error: Exception | None = None
    for client in clients:
        try:
            client.close()
        except Exception as exc:
            if first_error is None:
                first_error = exc
    return first_error


class ForgeCluster:
    """Failover/routing facade for horizontally deployed Forge services."""

    def __init__(
        self,
        endpoints: Sequence[ForgeEndpoint],
        *,
        strategy: RoutingStrategy = RoutingStrategy.ROUND_ROBIN,
        circuit_breaker: CircuitBreakerPolicy | None = None,
        total_timeout: float | None = None,
        max_attempts: int | None = None,
        client_factory: Callable[[ForgeEndpoint], ForgeClient] | None = None,
    ):
        if not endpoints:
            raise ValueError("at least one endpoint is required")
        names = [endpoint.name for endpoint in endpoints]
        if len(names) != len(set(names)):
            raise ValueError("endpoint names must be unique")
        validate_timeout(total_timeout)
        if max_attempts is not None and (type(max_attempts) is not int or max_attempts < 1):
            raise ValueError("max_attempts must be a positive integer")
        self._total_timeout = total_timeout
        self._max_attempts = max_attempts
        self.endpoints = tuple(endpoints)
        self._indices = {name: index for index, name in enumerate(names)}
        self.strategy = RoutingStrategy(strategy)
        self.circuit_breaker = circuit_breaker or CircuitBreakerPolicy()
        self._states = {endpoint.name: _EndpointState() for endpoint in self.endpoints}
        self._cursor = 0
        self._lock = threading.Lock()
        self._clients: dict[str, ForgeClient] = {}
        try:
            for endpoint in self.endpoints:
                self._clients[endpoint.name] = (
                    client_factory(endpoint)
                    if client_factory is not None
                    else ForgeClient(
                        endpoint.base_url,
                        api_key=endpoint.api_key,
                        bearer_token=endpoint.bearer_token,
                        allow_insecure_http=endpoint.allow_insecure_http,
                    )
                )
        except BaseException:
            _close_sync_clients(self._clients.values())
            raise

    def _ordered(self, routing_key: str | None) -> list[ForgeEndpoint]:
        candidates = [endpoint for endpoint in self.endpoints if self._states[endpoint.name].available(self.circuit_breaker)]
        if not candidates:
            return []
        with self._lock:
            offset = self._cursor % len(candidates)
            self._cursor += 1
        if self.strategy == RoutingStrategy.RENDEZVOUS and routing_key is not None:

            def score(endpoint: ForgeEndpoint) -> int:
                digest = hashlib.blake2b(f"{routing_key}\0{endpoint.name}".encode(), digest_size=16).digest()
                return int.from_bytes(digest, "big") * endpoint.weight

            return sorted(candidates, key=score, reverse=True)
        return candidates[offset:] + candidates[:offset]

    def request(
        self, method: str, path: str, *, routing_key: str | None = None, shared_idempotency_domain: str | None = None, **kwargs: Any
    ) -> ForgeResponse[Any]:
        budget = ClusterBudget(self._total_timeout, self._max_attempts)
        options = kwargs
        if self._total_timeout is not None or self._max_attempts is not None:
            options["_budget"] = budget
        failures: list[ClusterAttempt] = []
        candidates, allow_failover = _failover_plan(
            self.endpoints, self._ordered(routing_key), method, path, shared_idempotency_domain, options
        )
        for endpoint in candidates:
            budget.deadline.remaining()
            if budget.attempts == 0:
                raise _unavailable(failures, True)
            state = self._states[endpoint.name]
            generation = state.admit(self.circuit_breaker)
            if generation is None:
                continue
            budget.reserve()
            try:
                response = self._clients[endpoint.name].request(method, path, **options)
            except BaseException as exc:
                if not isinstance(exc, Exception) or not _retryable(exc):
                    state.finish(generation, self.circuit_breaker, success=None)
                    raise
                state.finish(generation, self.circuit_breaker, success=False)
                if not allow_failover:
                    raise
                budget.deadline.last_error = exc
                budget.deadline.remaining()
                failures.append(_summary(self._indices[endpoint.name], exc))
                continue
            state.finish(generation, self.circuit_breaker, success=True)
            return response
        raise _unavailable(failures, False)

    def call_operation(
        self,
        project: str,
        operation: str,
        payload: Mapping[str, Any],
        *,
        routing_key: str | None = None,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
        shared_idempotency_domain: str | None = None,
    ) -> ForgeResponse[Any]:
        return self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            routing_key=routing_key,
            json_body=dict(payload),
            idempotency_key=idempotency_key,
            retry_idempotent_operation=retry_idempotent_operation,
            shared_idempotency_domain=shared_idempotency_domain,
        )

    def bulk_create(
        self,
        project: str,
        resource: str,
        payloads: Iterable[Mapping[str, Any]],
        *,
        max_workers: int = 8,
        max_items: int = 10_000,
        idempotency_key: Callable[[int, Mapping[str, Any]], str | None] | None = None,
        routing_key: Callable[[int, Mapping[str, Any]], str | None] | None = None,
    ) -> list[BulkResult[ForgeResponse[Any]]]:
        if type(max_workers) is not int or not 1 <= max_workers <= 64:
            raise ValueError("max_workers must be between 1 and 64")
        values = [dict(payload) for payload in _bounded_values(payloads, max_items)]
        results: list[BulkResult[ForgeResponse[Any]] | None] = [None] * len(values)

        def submit(index: int) -> ForgeResponse[Any]:
            payload = values[index]
            return self.request(
                "POST",
                f"api/{_segment(project)}/v1/{_route(resource)}",
                routing_key=routing_key(index, payload) if routing_key else None,
                json_body=payload,
                idempotency_key=idempotency_key(index, payload) if idempotency_key else None,
            )

        indices = iter(range(len(values)))
        claim = threading.Lock()
        stop = threading.Event()

        def worker() -> None:
            while not stop.is_set():
                with claim:
                    index = next(indices, None)
                if index is None:
                    return
                try:
                    results[index] = BulkResult(index=index, value=submit(index))
                except Exception as exc:
                    results[index] = BulkResult(index=index, error=exc)

        with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="forge-bulk") as executor:
            try:
                futures = [executor.submit(worker) for _ in range(min(max_workers, len(values)))]
                for future in as_completed(futures):
                    future.result()
            finally:
                stop.set()
        return [result for result in results if result is not None]

    def health_all(self) -> dict[str, ForgeResponse[Any] | Exception]:
        result: dict[str, ForgeResponse[Any] | Exception] = {}
        for endpoint in self.endpoints:
            try:
                result[endpoint.name] = self._clients[endpoint.name].health()
            except Exception as exc:
                result[endpoint.name] = exc
        return result

    def close(self) -> None:
        first_error = _close_sync_clients(self._clients.values())
        if first_error is not None:
            raise first_error

    def __enter__(self) -> ForgeCluster:
        return self

    def __exit__(self, *_args: Any) -> None:
        self.close()


def _async_endpoint_client(endpoint: ForgeEndpoint) -> AsyncForgeClient:
    return AsyncForgeClient(
        endpoint.base_url, api_key=endpoint.api_key, bearer_token=endpoint.bearer_token, allow_insecure_http=endpoint.allow_insecure_http
    )


async def _close_async_clients(clients: Iterable[AsyncForgeClient]) -> list[Any]:
    async def close(client: AsyncForgeClient) -> None:
        await client.aclose()

    return await wait_owned(asyncio.gather(*(close(client) for client in clients), return_exceptions=True))


class AsyncForgeCluster:
    """Async cluster facade with bounded bulk concurrency."""

    def __init__(
        self,
        endpoints: Sequence[ForgeEndpoint],
        *,
        strategy: RoutingStrategy = RoutingStrategy.ROUND_ROBIN,
        circuit_breaker: CircuitBreakerPolicy | None = None,
        total_timeout: float | None = None,
        max_attempts: int | None = None,
        client_factory: Callable[[ForgeEndpoint], AsyncForgeClient] | None = None,
    ):
        if not endpoints:
            raise ValueError("at least one endpoint is required")
        names = [endpoint.name for endpoint in endpoints]
        if len(names) != len(set(names)):
            raise ValueError("endpoint names must be unique")
        validate_timeout(total_timeout)
        if max_attempts is not None and (type(max_attempts) is not int or max_attempts < 1):
            raise ValueError("max_attempts must be a positive integer")
        self._total_timeout = total_timeout
        self._max_attempts = max_attempts
        self.endpoints = tuple(endpoints)
        self._indices = {name: index for index, name in enumerate(names)}
        self.strategy = RoutingStrategy(strategy)
        self.circuit_breaker = circuit_breaker or CircuitBreakerPolicy()
        factory = client_factory if client_factory is not None else _async_endpoint_client
        self._clients = {endpoint.name: factory(endpoint) for endpoint in self.endpoints}
        self._states = {endpoint.name: _EndpointState() for endpoint in self.endpoints}
        self._cursor = 0
        self._lock = asyncio.Lock()

    @classmethod
    async def create(
        cls,
        endpoints: Sequence[ForgeEndpoint],
        *,
        strategy: RoutingStrategy = RoutingStrategy.ROUND_ROBIN,
        circuit_breaker: CircuitBreakerPolicy | None = None,
        total_timeout: float | None = None,
        max_attempts: int | None = None,
        client_factory: Callable[[ForgeEndpoint], AsyncForgeClient] | None = None,
    ) -> AsyncForgeCluster:
        """Build a cluster and drain earlier clients if a later factory raises."""
        factory = client_factory if client_factory is not None else _async_endpoint_client
        acquired: list[AsyncForgeClient] = []

        def acquire(endpoint: ForgeEndpoint) -> AsyncForgeClient:
            client = factory(endpoint)
            acquired.append(client)
            return client

        try:
            return cls(
                endpoints,
                strategy=strategy,
                circuit_breaker=circuit_breaker,
                total_timeout=total_timeout,
                max_attempts=max_attempts,
                client_factory=acquire,
            )
        except BaseException:
            await _close_async_clients(acquired)
            raise

    async def _ordered(self, routing_key: str | None) -> list[ForgeEndpoint]:
        candidates = [endpoint for endpoint in self.endpoints if self._states[endpoint.name].available(self.circuit_breaker)]
        if not candidates:
            return []
        if self.strategy == RoutingStrategy.RENDEZVOUS and routing_key is not None:
            return sorted(
                candidates,
                key=lambda endpoint: (
                    int.from_bytes(hashlib.blake2b(f"{routing_key}\0{endpoint.name}".encode(), digest_size=16).digest(), "big")
                    * endpoint.weight
                ),
                reverse=True,
            )
        async with self._lock:
            offset = self._cursor % len(candidates)
            self._cursor += 1
        return candidates[offset:] + candidates[:offset]

    async def request(
        self, method: str, path: str, *, routing_key: str | None = None, shared_idempotency_domain: str | None = None, **kwargs: Any
    ) -> ForgeResponse[Any]:
        budget = ClusterBudget(self._total_timeout, self._max_attempts)
        options = kwargs
        if self._total_timeout is not None or self._max_attempts is not None:
            options["_budget"] = budget
        failures: list[ClusterAttempt] = []
        candidates, allow_failover = _failover_plan(
            self.endpoints, await self._ordered(routing_key), method, path, shared_idempotency_domain, options
        )
        for endpoint in candidates:
            budget.deadline.remaining()
            if budget.attempts == 0:
                raise _unavailable(failures, True)
            state = self._states[endpoint.name]
            generation = state.admit(self.circuit_breaker)
            if generation is None:
                continue
            budget.reserve()
            try:
                response = await self._clients[endpoint.name].request(method, path, **options)
            except BaseException as exc:
                if not isinstance(exc, Exception) or not _retryable(exc):
                    state.finish(generation, self.circuit_breaker, success=None)
                    raise
                state.finish(generation, self.circuit_breaker, success=False)
                if not allow_failover:
                    raise
                budget.deadline.last_error = exc
                budget.deadline.remaining()
                failures.append(_summary(self._indices[endpoint.name], exc))
                continue
            state.finish(generation, self.circuit_breaker, success=True)
            return response
        raise _unavailable(failures, False)

    async def call_operation(
        self,
        project: str,
        operation: str,
        payload: Mapping[str, Any],
        *,
        routing_key: str | None = None,
        idempotency_key: str | None = None,
        retry_idempotent_operation: bool = False,
        shared_idempotency_domain: str | None = None,
    ) -> ForgeResponse[Any]:
        return await self.request(
            "POST",
            f"api/{_segment(project)}/v1/rpc/{_segment(operation)}",
            routing_key=routing_key,
            json_body=dict(payload),
            idempotency_key=idempotency_key,
            retry_idempotent_operation=retry_idempotent_operation,
            shared_idempotency_domain=shared_idempotency_domain,
        )

    async def bulk(
        self,
        operations: Iterable[Callable[[], Awaitable[T]]],
        *,
        concurrency: int = 16,
        max_items: int = 10_000,
    ) -> list[BulkResult[T]]:
        if type(concurrency) is not int or not 1 <= concurrency <= 256:
            raise ValueError("concurrency must be between 1 and 256")
        bounded_operations = _bounded_values(operations, max_items)
        results: list[BulkResult[T] | None] = [None] * len(bounded_operations)

        async def run(index: int) -> None:
            try:
                results[index] = BulkResult(index=index, value=await bounded_operations[index]())
            except Exception as exc:
                results[index] = BulkResult(index=index, error=exc)

        indices = iter(range(len(bounded_operations)))
        pending: set[asyncio.Task[None]] = set()
        try:
            while True:
                for index in islice(indices, concurrency - len(pending)):
                    pending.add(asyncio.create_task(run(index)))
                if not pending:
                    break
                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                # Surface cancellation before admitting any more writes.
                for task in done:
                    task.result()
        except BaseException:
            await _cancel_and_drain(pending)
            raise
        return [result for result in results if result is not None]

    async def health_all(self) -> dict[str, ForgeResponse[Any] | Exception]:
        async def health(endpoint: ForgeEndpoint):
            try:
                return endpoint.name, await self._clients[endpoint.name].health()
            except Exception as exc:
                return endpoint.name, exc

        return dict(await _gather_owned([asyncio.create_task(health(endpoint)) for endpoint in self.endpoints]))

    async def aclose(self) -> None:
        results = await _close_async_clients(self._clients.values())
        for result in results:
            if isinstance(result, BaseException):
                raise result

    async def __aenter__(self) -> AsyncForgeCluster:
        return self

    async def __aexit__(self, *_args: Any) -> None:
        await self.aclose()
