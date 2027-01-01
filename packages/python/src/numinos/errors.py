"""Error types and agent-pay recharge constants."""

from typing import Any, Dict, Optional, Tuple

ACCOUNT_URL = "https://www.numinosnumerology.com/account"
PRICING_URL = "https://www.numinosnumerology.com/pricing"

#: Recharge pricing for agent keys (``nag_``). Plan keys (``nmk_``) are billed with the plan.
RECHARGE_OPTIONS = {
    "small": {"usd": 5, "calls": 125},
    "medium": {"usd": 20, "calls": 500},
    "large": {"usd": 50, "calls": 1250},
}


class NuminosValidationError(ValueError):
    """Input rejected before any request was sent, so it never costs a call.

    Attributes:
        field: name of the rejected argument.
    """

    def __init__(self, field: str, message: str):
        super().__init__(field, message)
        self.field = field

    def __str__(self) -> str:
        return f"{self.args[0]}: {self.args[1]}"


class NuminosApiError(Exception):
    """Any failed call: an HTTP error, an unusable response, a timeout or a network failure.

    Attributes:
        status: HTTP status code, or 0 when no response arrived.
        code: machine-readable code. From the API: ``invalid_api_key``, ``plan_required``,
            ``rate_limit_exceeded``... From the SDK: ``network_error``, ``timeout``,
            ``invalid_response``, ``unexpected_redirect``, ``recharge_failed``.
        body: the parsed error body (``{error, message, remediation}``), or an empty dict.
        retry_after_seconds: how long to wait before retrying, when the server said so.
        request_id: server request id. Quote it when you contact support.
        idempotency_key: key sent with this request. Pass it again to repeat the same
            recharge without paying twice.
        outcome_unknown: True when the server may have processed the request (and charged
            for it) although it failed here.
    """

    def __init__(
        self,
        status: int,
        body: Optional[Dict[str, Any]] = None,
        retry_after_seconds: Optional[float] = None,
        *,
        request_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        outcome_unknown: bool = False,
    ):
        self.status = status
        self.body: Dict[str, Any] = body or {}
        error = self.body.get("error")
        self.code: Optional[str] = error if isinstance(error, str) else None
        self.retry_after_seconds = retry_after_seconds
        self.request_id = request_id
        self.idempotency_key = idempotency_key
        self.outcome_unknown = outcome_unknown
        super().__init__(status, self.body, retry_after_seconds)

    def __reduce__(self) -> Tuple[Any, ...]:
        # Errors cross process boundaries in Celery, multiprocessing and the like.
        return type(self), (self.status, self.body, self.retry_after_seconds), dict(self.__dict__)

    @property
    def is_payment_required(self) -> bool:
        """True on HTTP 402: agent key balance exhausted, recharge required."""
        return self.status == 402

    @property
    def help_url(self) -> Optional[str]:
        """Page that fixes the problem: create a key, buy a plan or add credit."""
        if self.status == 402:
            url = self.body.get("payment_url")
            return url if isinstance(url, str) and url.startswith("https://") else ACCOUNT_URL
        if self.code == "plan_required" or self.status == 429:
            return PRICING_URL
        return ACCOUNT_URL if self.status == 401 else None

    def __str__(self) -> str:
        message = self.body.get("message")
        return f"NUMINOS API error {self.status}: {message or self.code or 'Unknown error'}"
