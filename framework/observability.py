from __future__ import annotations

import time
from contextlib import contextmanager

try:
    from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
except ImportError:
    CONTENT_TYPE_LATEST = "text/plain"
    Counter = Gauge = Histogram = None
    generate_latest = None

_REQUESTS = Counter("json_api_forge_requests_total", "HTTP requests", ["project", "method", "status"]) if Counter else None
_LATENCY = Histogram("json_api_forge_request_duration_seconds", "HTTP latency", ["project", "method"]) if Histogram else None
_AUDIT_DROPPED = (
    Counter("json_api_forge_audit_dropped_total", "Audit events dropped because the bounded queue was full") if Counter else None
)
_AUDIT_WRITE_FAILURES = Counter("json_api_forge_audit_write_failures_total", "Failed audit database batch writes") if Counter else None
_CONCURRENCY_REJECTED = (
    Counter("json_api_forge_concurrency_rejections_total", "Requests rejected by the concurrency gate", ["reason"]) if Counter else None
)
_MEMORY_LIMITER_BUCKETS = (
    Gauge("json_api_forge_memory_limiter_buckets", "Live in-process rate limiter buckets", ["kind"]) if Gauge else None
)
_MEMORY_LIMITER_OVERFLOW = (
    Counter("json_api_forge_memory_limiter_overflow_total", "Rate limit checks routed to overflow buckets") if Counter else None
)
_MEMORY_LIMITER_REJECTED = (
    Counter("json_api_forge_memory_limiter_rejected_total", "Memory rate limit rejections", ["kind"]) if Counter else None
)
_EDITOR_LOGIN = (
    Counter("json_api_forge_editor_login_total", "Editor login failures, blocked requests and expired attempt records", ["outcome"])
    if Counter
    else None
)
_JWKS_REFRESH = Counter("json_api_forge_jwks_refresh_total", "JWKS fetch attempts by outcome", ["outcome"]) if Counter else None
_AUDIT_QUEUE = Gauge("json_api_forge_audit_queue_size", "Current audit queue depth") if Gauge else None
_STAGES = (
    Histogram("json_api_forge_stage_duration_seconds", "Startup and request stage latency", ["project", "stage"]) if Histogram else None
)


def observe_editor_login(*, blocked: bool = False, expired: int = 0) -> None:
    if _EDITOR_LOGIN is not None:
        _EDITOR_LOGIN.labels(outcome="blocked" if blocked else "failed").inc()
        if expired > 0:
            _EDITOR_LOGIN.labels(outcome="expired").inc(expired)


@contextmanager
def observe_jwks_refresh():
    """Count one provider refresh, excluding callers sharing its result."""
    outcome = "failure"
    try:
        yield
        outcome = "success"
    finally:
        if _JWKS_REFRESH is not None:
            _JWKS_REFRESH.labels(outcome=outcome).inc()


@contextmanager
def measure_stage(project: str, stage: str):
    """Call sites use fixed stage names; credentials, URLs and SQL are never labels."""
    started = time.perf_counter()
    try:
        yield
    finally:
        observe_stage(project, stage, time.perf_counter() - started)


def observe_stage(project: str, stage: str, seconds: float):
    if _STAGES is not None:
        _STAGES.labels(project=project, stage=stage).observe(seconds)


def observe(project: str, method: str, status: int, seconds: float) -> None:
    if _REQUESTS is None:
        return
    _REQUESTS.labels(project=project or "global", method=method, status=str(status)).inc()
    _LATENCY.labels(project=project or "global", method=method).observe(seconds)


def observe_concurrency_rejection(reason: str) -> None:
    if _CONCURRENCY_REJECTED is not None:
        _CONCURRENCY_REJECTED.labels(reason=reason).inc()


def observe_memory_limiter_buckets(normal_delta: int, overflow_delta: int) -> None:
    if _MEMORY_LIMITER_BUCKETS is not None:
        _MEMORY_LIMITER_BUCKETS.labels(kind="normal").inc(normal_delta)
        _MEMORY_LIMITER_BUCKETS.labels(kind="overflow").inc(overflow_delta)


def observe_memory_limiter_overflow() -> None:
    if _MEMORY_LIMITER_OVERFLOW is not None:
        _MEMORY_LIMITER_OVERFLOW.inc()


def observe_memory_limiter_rejection(*, overflow: bool) -> None:
    if _MEMORY_LIMITER_REJECTED is not None:
        _MEMORY_LIMITER_REJECTED.labels(kind="overflow" if overflow else "normal").inc()


def observe_audit_drop(count: int = 1) -> None:
    if _AUDIT_DROPPED is not None:
        _AUDIT_DROPPED.inc(count)


def observe_audit_write_failure(count: int = 1) -> None:
    if _AUDIT_WRITE_FAILURES is not None:
        _AUDIT_WRITE_FAILURES.inc(count)


def observe_audit_queue(size: int) -> None:
    if _AUDIT_QUEUE is not None:
        _AUDIT_QUEUE.set(size)


def metrics_payload() -> tuple[bytes, str]:
    if generate_latest is None:
        return b"prometheus-client is not installed\n", "text/plain"
    return generate_latest(), CONTENT_TYPE_LATEST
