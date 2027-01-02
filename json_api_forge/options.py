from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from ._deadline import validate_timeout

SAFE_READ_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True, slots=True, kw_only=True)
class TransportOptions:
    """Per-client connection limits, optional pool wait cap and verified TLS credentials."""

    max_connections: int = 100
    max_keepalive_connections: int | None = None
    pool_timeout: float | None = None
    ca_file: str | Path | None = field(default=None, repr=False)
    client_cert_file: str | Path | None = field(default=None, repr=False)
    client_key_file: str | Path | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        for path in (self.ca_file, self.client_cert_file, self.client_key_file):
            if path is not None and (not isinstance(path, (str, Path)) or not str(path).strip() or "\0" in str(path)):
                raise ValueError("TLS files must be non-empty paths")
        if (self.client_cert_file is None) != (self.client_key_file is None):
            raise ValueError("client_cert_file and client_key_file must be supplied together")
        if type(self.max_connections) is not int or self.max_connections < 1:
            raise ValueError("max_connections must be a positive integer")
        idle = self.max_keepalive_connections
        if idle is None:
            object.__setattr__(self, "max_keepalive_connections", min(20, self.max_connections))
        elif type(idle) is not int or not 0 <= idle <= self.max_connections:
            raise ValueError("max_keepalive_connections must be an integer between zero and max_connections")
        if self.pool_timeout is not None and (type(self.pool_timeout) not in (int, float) or not 0 < self.pool_timeout <= 900):
            raise ValueError("pool_timeout must be positive and at most 900 seconds")


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Bounded retry policy; mutation replay requires an explicit operation contract."""

    max_attempts: int = 3
    backoff_seconds: float = 0.2
    max_backoff_seconds: float = 2.0
    multiplier: float = 2.0
    jitter_ratio: float = 0.15
    retry_statuses: frozenset[int] = field(default_factory=lambda: frozenset({408, 425, 429, 502, 503, 504}))

    total_timeout: float | None = field(default=None, kw_only=True)
    utc_clock: Callable[[], datetime] = field(default=_utc_now, kw_only=True, repr=False, compare=False)

    def __post_init__(self) -> None:
        validate_timeout(self.total_timeout)
        if type(self.max_attempts) is not int or not 1 <= self.max_attempts <= 10:
            raise ValueError("max_attempts must be between 1 and 10")
        if not callable(self.utc_clock):
            raise ValueError("utc_clock must be callable")
        for value in (self.backoff_seconds, self.max_backoff_seconds, self.multiplier, self.jitter_ratio):
            if type(value) not in (int, float):
                raise ValueError("retry timing options must be numeric")
        if not 0 <= self.backoff_seconds <= self.max_backoff_seconds <= 60:
            raise ValueError("retry backoff values are invalid")
        if not 1 <= self.multiplier <= 10:
            raise ValueError("multiplier must be between 1 and 10")
        if not 0 <= self.jitter_ratio <= 1:
            raise ValueError("jitter_ratio must be between 0 and 1")
        if not isinstance(self.retry_statuses, (set, frozenset, tuple, list)):
            raise ValueError("retry_statuses must be a collection of status codes")
        if any(type(status) is not int or status < 400 or status > 599 for status in self.retry_statuses):
            raise ValueError("retry_statuses must contain HTTP error status codes")

        object.__setattr__(self, "retry_statuses", frozenset(self.retry_statuses))

    def permits(self, method: str, *, idempotency_key: str | None, retry_idempotent_operation: bool = False) -> bool:
        return method.upper() in SAFE_READ_METHODS or (
            method.upper() == "POST" and retry_idempotent_operation is True and bool(idempotency_key and idempotency_key.strip())
        )

    def delay(self, failed_attempt: int, *, retry_after: str | None = None) -> float:
        if type(failed_attempt) is not int or not 1 <= failed_attempt <= 10:
            raise ValueError("failed_attempt must be between 1 and 10")
        if retry_after is not None:
            try:
                parsed = float(retry_after)
            except ValueError:
                try:
                    when = parsedate_to_datetime(retry_after)
                except (TypeError, ValueError, OverflowError, IndexError):
                    parsed = -1
                else:
                    # The obsolete HTTP asctime form has no time zone.
                    if when.tzinfo is None:
                        when = when.replace(tzinfo=timezone.utc)
                    parsed = max(0.0, (when - self.utc_clock()).total_seconds())
            if math.isfinite(parsed) and parsed >= 0:
                return min(parsed, self.max_backoff_seconds)
        base = min(self.backoff_seconds * (self.multiplier ** (failed_attempt - 1)), self.max_backoff_seconds)
        if not base or not self.jitter_ratio:
            return base
        return min(self.max_backoff_seconds, max(0.0, base + random.uniform(-base * self.jitter_ratio, base * self.jitter_ratio)))
