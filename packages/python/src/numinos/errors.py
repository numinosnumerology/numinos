"""Shared error type and agent-pay recharge constants."""

from typing import Any, Dict, Optional

RECHARGE_OPTIONS = {
    "small": {"usd": 5, "calls": 125},
    "medium": {"usd": 20, "calls": 500},
    "large": {"usd": 50, "calls": 1250},
}


class NuminosApiError(Exception):
    """HTTP error from the NUMINOS API.

    Attributes:
        status: HTTP status code.
        code: machine-readable code, e.g. ``invalid_api_key``,
            ``plan_required``, ``insufficient_credits``.
        body: the full parsed error body (``{error, message, remediation}``).
        retry_after_seconds: present on HTTP 429.
    """

    def __init__(self, status: int, body: Optional[Dict[str, Any]] = None,
                 retry_after_seconds: Optional[int] = None):
        self.status = status
        self.body = body or {}
        self.code = self.body.get("error")
        self.retry_after_seconds = retry_after_seconds

    @property
    def is_payment_required(self) -> bool:
        """True on HTTP 402: agent key balance exhausted, recharge required."""
        return self.status == 402

    def __str__(self) -> str:
        msg = self.body.get("message") or self.body.get("error") or "Unknown error"
        return f"NUMINOS API error {self.status}: {msg}"
