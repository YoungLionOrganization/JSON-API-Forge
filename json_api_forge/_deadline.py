from __future__ import annotations

from sys import float_info
from time import monotonic

from .errors import ForgeDeadlineExceeded, ForgeError


def validate_timeout(value: float | None) -> None:
    if value is not None and (type(value) not in (int, float) or not 0 < value <= float_info.max):
        raise ValueError("total_timeout must be finite and positive")


class Deadline:
    """One monotonic budget for a logical request, including retry waits."""

    def __init__(self, seconds: float | None):
        self.expires = None if seconds is None else monotonic() + seconds
        self.last_error: ForgeError | None = None

    def remaining(self) -> float | None:
        if self.expires is None:
            return None
        remaining = self.expires - monotonic()
        if remaining <= 0:
            raise ForgeDeadlineExceeded("Request deadline expired") from self.last_error
        return remaining

    def before_sleep(self, delay: float, error: ForgeError) -> float:
        self.last_error = error
        remaining = self.remaining()
        if remaining is not None and delay >= remaining:
            raise ForgeDeadlineExceeded("Retry delay would exhaust request deadline") from error
        return delay


class ClusterBudget:
    """Per-request admission shared by the endpoint loop and client retries."""

    def __init__(self, seconds: float | None, attempts: int | None):
        self.deadline = Deadline(seconds)
        self.attempts = attempts

    def reserve(self) -> bool:
        if self.attempts is None:
            return True
        if self.attempts == 0:
            return False
        self.attempts -= 1
        return True

    def endpoint_deadline(self, timeout: float | None) -> Deadline:
        local = Deadline(timeout)
        outer = self.deadline.expires
        if outer is not None and (local.expires is None or outer < local.expires):
            local.expires = outer
        local.last_error = self.deadline.last_error
        return local
