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
