"""Shared response handling used by both sync and async clients."""

from typing import Any

import httpx

from .errors import NuminosApiError


def handle_response(resp: httpx.Response) -> Any:
    """Raise NuminosApiError on >=400, else unwrap {result: ...}."""
    if resp.status_code >= 400:
        try:
            err_body = resp.json()
        except ValueError:
            err_body = {"error": "http_error", "message": resp.text[:500]}
        retry_after = resp.headers.get("Retry-After")
        raise NuminosApiError(
            resp.status_code,
            err_body,
            int(retry_after) if retry_after and retry_after.isdigit() else None,
        )
    data = resp.json()
    return data.get("result", data)
