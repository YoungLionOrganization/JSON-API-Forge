from __future__ import annotations

import asyncio
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal


def safe_error_text(value: Any) -> str:
    """Bound printable diagnostics; structured HTTP detail remains available separately."""
    # Truncating first can remove the final @ from URL credentials and leave
    # their private prefix visible. Redact the complete field, then bound it.
    result = str(value)
    result = re.sub(r"(?i)(https?://)[^/\s@]+@", r"\1[redacted]@", result)
    result = re.sub(r"(?i)\bBearer\s+[^\s,;\"']+", "Bearer [redacted]", result)
    result = re.sub(
        r"(?i)(\b(?:password|passwd|token|secret|api[_-]?key|authorization)\b[\"']?\s*[:=]\s*)(?:[\"'][^\"'\r\n]*[\"']|[^\s,;&}]+)",
        r"\1[redacted]",
        result,
    )
    return "".join(" " if unicodedata.category(char) in {"Cc", "Cf"} else char for char in result[:4096])


class ForgeError(RuntimeError):
    """Base exception raised by the JSON API Forge client."""


class ForgeIntegrityError(ForgeError):
    """A streamed response failed a declared length or expected digest check."""


class ForgeAttachmentDurabilityError(ForgeError, OSError):
    """The destination is visible but the filesystem did not confirm durability."""

    committed = True

    def __init__(self, destination: Path):
        super().__init__("Attachment committed, but durability is uncertain. Inspect the destination before retrying.")
        self.destination = destination


class ForgeAttachmentCommittedOnCancel(asyncio.CancelledError):
    """The download was cancelled but the complete attachment was published."""

    committed = True

    def __init__(self, destination: Path):
        super().__init__("Attachment committed during cancellation. Inspect the destination before retrying.")
        self.destination = destination

    @classmethod
    def from_cancellation(cls, error: asyncio.CancelledError) -> ForgeAttachmentCommittedOnCancel | None:
        """Read the outcome from a directly awaited download or its task."""
        if isinstance(error, cls):
            return error
        # Python 3.10 wraps a task's original cancellation in a fresh one.
        original = error.__context__
        return original if isinstance(original, cls) else None


class ForgePaginationLimit(ForgeError):
    """Traversal stopped at a page boundary. Keep resume parameters private."""

    def __init__(self, reason: str, resume_params: dict[str, int | str]):
        super().__init__(f"Pagination budget exhausted: {reason}")
        self.reason = reason
        self.resume_params = resume_params


class ForgeTransportError(ForgeError):
    """The server could not be reached or timed out."""


class ForgeDeadlineExceeded(ForgeTransportError):
    """The total request budget expired or could not accommodate another attempt."""


class ForgeResponseTooLarge(ForgeError):
    """A response exceeded the configured safety limit."""


@dataclass(frozen=True, slots=True)
class ClusterAttempt:
    """One failed endpoint visit in routing order, without remote text."""

    endpoint_index: int
    kind: Literal["http", "timeout", "transport"]
    status_code: int | None = None


class ForgeClusterUnavailable(ForgeError):
    """No configured cluster endpoint could complete the request."""

    def __init__(
        self,
        message: str,
        *,
        attempts: tuple[ClusterAttempt, ...] = (),
        reason: Literal["exhausted", "attempt_limit", "circuits_open"] = "exhausted",
    ):
        super().__init__(message)
        self.attempts = attempts
        self.reason = reason


class ForgeIntegrationError(ForgeError):
    """An optional integration is missing or returned an incompatible value."""


class ForgeSessionError(ForgeError):
    """The Editor control-plane session is missing or malformed."""


@dataclass(slots=True)
class ForgeHTTPError(ForgeError):
    status_code: int
    detail: Any
    request_id: str | None = None
    retry_after: str | None = None

    def __str__(self) -> str:
        suffix = f" request_id={safe_error_text(self.request_id)[:128]}" if self.request_id else ""
        return f"JSON API Forge returned HTTP {self.status_code}: {safe_error_text(self.detail)}{suffix}"


@dataclass(slots=True)
class ForgeDocumentConflict(ForgeHTTPError):
    """The reviewed document revision is stale. Fetch and compare before saving again."""

    current_sha256: str | None = None


class ForgeDuplicateJSONMemberError(ForgeHTTPError):
    """The response contained ambiguous duplicate JSON object members."""


class ForgeSessionExpired(ForgeHTTPError, ForgeSessionError):
    """The server rejected the session used by this control-plane request."""
