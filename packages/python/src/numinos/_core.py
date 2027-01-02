"""Everything the sync and async clients share: settings, requests, responses, retries."""

import json
import math
import random
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Dict, Mapping, Optional, Union
from urllib.parse import quote, urlsplit

import httpx

from .errors import ACCOUNT_URL, RECHARGE_OPTIONS, NuminosApiError, NuminosValidationError

__version__ = "1.0.0"
DEFAULT_BASE_URL = "https://www.numinosnumerology.com/api/v1"
#: Payments have their own address: the website does not forward them.
PAY_URL = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay"

#: Longest wait the SDK does on its own. Longer waits are reported, never slept through.
MAX_WAIT_SECONDS = 30
#: httpx failures that happen before the request leaves this machine.
NEVER_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)


@dataclass(frozen=True)
class Request:
    method: str
    url: str
    retries: int
    #: Repeating the request can never cost anything.
    free: bool
    timeout: float
    content: Optional[bytes] = None
    idempotency_key: Optional[str] = None

    @property
    def headers(self) -> Dict[str, str]:
        headers = {} if self.content is None else {"Content-Type": "application/json"}
        if self.idempotency_key:
            headers["Idempotency-Key"] = self.idempotency_key
        return headers


class Core:
    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        compact: bool = False,
        timeout: float = 30.0,
        max_retries: int = 2,
        retry_unknown_outcome: bool = False,
    ):
        self._api_key = check_key(api_key)
        self._base_url = check_base_url(base_url)
        self._compact = compact
        self._timeout = check_timeout(timeout)
        if isinstance(max_retries, bool) or not isinstance(max_retries, int) or not 0 <= max_retries <= 10:
            raise NuminosValidationError("max_retries", "must be a whole number from 0 to 10")
        self._max_retries = max_retries
        self._retry_unknown_outcome = retry_unknown_outcome

    def _http_options(self) -> Dict[str, Any]:
        return {
            "headers": {
                "X-API-Key": self._api_key,
                "X-Client-Info": f"numinos-python/{__version__}",
                "User-Agent": f"numinos-python/{__version__}",
            },
            # A redirect would hand the API key to another address, so it is never followed.
            "follow_redirects": False,
        }

    # --- Requests ---------------------------------------------------------

    def _calculation(self, endpoint: str, params: Mapping[str, Any], timeout: Optional[float] = None,
                     idempotency_key: Optional[str] = None) -> Request:
        body = {**params, "endpoint": endpoint}
        if self._compact:
            body["compact"] = True
        return Request(
            "POST", self._base_url, self._max_retries, False, self._timeout_or(timeout),
            json.dumps(body, allow_nan=False).encode(), check_idempotency_key(idempotency_key) or str(uuid.uuid4()),
        )

    def _free_get(self, path: str, timeout: Optional[float]) -> Request:
        return Request("GET", self._pay_url(path), self._max_retries, True, self._timeout_or(timeout))

    def _status_request(self, payment_intent_id: str, timeout: Optional[float]) -> Request:
        if not isinstance(payment_intent_id, str) or not payment_intent_id.strip():
            raise NuminosValidationError("payment_intent_id", "must not be empty")
        return self._free_get(f"/status?payment_intent_id={quote(payment_intent_id, safe='')}", timeout)

    def _recharge_request(self, option: Optional[str], amount_cents: Optional[int], timeout: Optional[float],
                          idempotency_key: Optional[str]) -> Request:
        url = self._pay_url("")
        body: Dict[str, Any]
        if amount_cents is None and isinstance(option, str) and option in RECHARGE_OPTIONS:
            body = {"recharge_option": option}
        elif option is None and type(amount_cents) is int and amount_cents > 0:
            body = {"amount_cents": amount_cents}
        else:
            raise NuminosValidationError(
                "option", "give either 'small', 'medium' or 'large', or amount_cents=<whole number>")
        return Request("POST", url, 0, False, self._timeout_or(timeout), json.dumps(body).encode(),
                       check_idempotency_key(idempotency_key) or str(uuid.uuid4()))

    def _pay_url(self, path: str) -> str:
        if not self._api_key.startswith("nag_"):
            raise NuminosValidationError(
                "api_key", "agent payments need an agent key (nag_). Plan keys are billed with the plan.")
        if self._base_url == DEFAULT_BASE_URL:
            return PAY_URL + path
        if not self._base_url.endswith("/numinos-api"):
            raise NuminosValidationError("base_url", "must end in /numinos-api to find the payment endpoint")
        return self._base_url[:-len("numinos-api")] + "agent-pay" + path

    def _timeout_or(self, timeout: Optional[float]) -> float:
        return self._timeout if timeout is None else check_timeout(timeout)

    # --- Responses ----------------------------------------------------------

    def _transport_error(self, error: httpx.HTTPError, request: Request) -> NuminosApiError:
        timed_out = isinstance(error, httpx.TimeoutException)
        message = f"No complete response within {request.timeout:g} seconds" if timed_out else (
            str(error) or type(error).__name__)
        return NuminosApiError(
            0, {"error": "timeout" if timed_out else "network_error", "message": self._redact(message)},
            idempotency_key=request.idempotency_key, outcome_unknown=not isinstance(error, NEVER_SENT))

    def _parse(self, status: int, headers: httpx.Headers, content: bytes, request: Request) -> Dict[str, Any]:
        request_id, key = headers.get("x-request-id"), request.idempotency_key
        if 300 <= status < 400:
            raise NuminosApiError(
                status, {"error": "unexpected_redirect",
                         "message": "The server tried to redirect this request. Check base_url."},
                request_id=request_id, idempotency_key=key)
        text = self._redact(content.decode("utf-8", "replace"))
        try:
            data = json.loads(text)
        except (ValueError, RecursionError):
            data = None
        if not 200 <= status < 300:
            body = data if isinstance(data, dict) else {
                "error": "http_error", "message": text.strip()[:500] or f"HTTP {status}"}
            raise NuminosApiError(status, body, retry_after(headers.get("Retry-After"), body), request_id=request_id,
                                  idempotency_key=key, outcome_unknown=status >= 500 and status != 503)
        if not isinstance(data, dict) or (
                isinstance(data.get("error"), str) and "result" not in data and "success" not in data):
            raise NuminosApiError(
                status, {**(data if isinstance(data, dict) else {}), "error": "invalid_response",
                         "message": "The server answered with something other than a result."},
                request_id=request_id, idempotency_key=key, outcome_unknown=True)
        return data

    def _retry_wait(self, error: NuminosApiError, attempt: int, request: Request) -> Optional[float]:
        """Seconds to wait before the next attempt, or None when there must not be one."""
        if attempt >= request.retries:
            return None
        if error.status in (429, 503):
            allowed = True
        elif error.outcome_unknown:
            allowed = (request.free or self._retry_unknown_outcome) and error.code != "invalid_response"
        else:
            allowed = error.status == 0
        if not allowed:
            return None
        backoff = min(0.5 * 2 ** attempt, 8) * random.uniform(0.5, 1)
        wait = backoff if error.retry_after_seconds is None else error.retry_after_seconds
        return wait if wait <= MAX_WAIT_SECONDS else None

    def _redact(self, text: str) -> str:
        return text.replace(self._api_key, "[API key]")


def unwrap(data: Dict[str, Any]) -> Any:
    result = data.get("result")
    return data if result is None else result


def check_recharged(data: Dict[str, Any], request: Request) -> Any:
    if data.get("success") is not True:
        raise NuminosApiError(200, {**data, "error": "recharge_failed"}, idempotency_key=request.idempotency_key)
    return data


def check_key(value: Any) -> str:
    key = value.strip() if isinstance(value, str) else ""
    if not key:
        raise NuminosValidationError("api_key", f"an API key is required. Get one at {ACCOUNT_URL}")
    if not re.fullmatch(r"[\x21-\x7e]+", key):
        raise NuminosValidationError(
            "api_key", "contains spaces or characters that no API key has. Copy it again from your account.")
    return key


def check_base_url(value: str) -> str:
    try:
        url = urlsplit(value)
        host, _ = url.hostname, url.port
    except (ValueError, AttributeError, TypeError):
        raise NuminosValidationError("base_url", "is not a valid URL") from None
    if not host:
        raise NuminosValidationError("base_url", "is not a valid URL")
    if url.scheme != "https" and not (url.scheme == "http" and host in ("localhost", "127.0.0.1", "::1")):
        raise NuminosValidationError("base_url", "must use https, otherwise the API key travels unencrypted")
    if url.username or url.password or url.query or url.fragment:
        raise NuminosValidationError("base_url", "must not contain credentials, a query or a fragment")
    return value.rstrip("/")


def check_timeout(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < math.inf:
        raise NuminosValidationError("timeout", "must be a number of seconds above 0")
    return float(value)


def check_idempotency_key(value: Optional[str]) -> Optional[str]:
    if value is not None and not (isinstance(value, str) and re.fullmatch(r"[\x21-\x7e]{1,255}", value)):
        raise NuminosValidationError("idempotency_key", "must be 1 to 255 visible ASCII characters")
    return value


def retry_after(header: Optional[str], body: Mapping[str, Any]) -> Union[int, float, None]:
    """`Retry-After` may be seconds or an HTTP date; the API also repeats it in the body."""
    value = (header or "").strip()
    if re.fullmatch(r"[0-9]{1,15}", value):
        return int(value)
    if value:
        try:
            at = parsedate_to_datetime(value)
            if at.tzinfo is None:
                at = at.replace(tzinfo=timezone.utc)
            return max(0, math.ceil((at - datetime.now(timezone.utc)).total_seconds()))
        except (TypeError, ValueError, IndexError, OverflowError):
            pass
    seconds = body.get("retry_after_seconds")
    if isinstance(seconds, (int, float)) and not isinstance(seconds, bool) and 0 <= seconds < math.inf:
        return seconds
    return None
