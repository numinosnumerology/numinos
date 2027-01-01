"""Synchronous NUMINOS client (httpx)."""

from typing import Any, Dict, Optional

import httpx

from .errors import NuminosApiError
from .response import handle_response

DEFAULT_BASE_URL = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api"


class NuminosClient:
    """Sync client for the 17 NUMINOS REST endpoints.

    Args:
        api_key: ``nmk_`` (human plan) or ``nag_`` (agent) key. Required.
        base_url: override the production endpoint (tests/proxies).
        compact: send ``"compact": true`` on every call (40-52% fewer tokens).
        timeout: per-request timeout in seconds (default 30).
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        compact: bool = False,
        timeout: float = 30.0,
    ):
        if not api_key:
            raise ValueError("NuminosClient requires an API key. Get one at https://www.numinosnumerology.com/account")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._compact = compact
        self._timeout = timeout

    def _call(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        body: Dict[str, Any] = {"endpoint": endpoint, **(params or {})}
        if self._compact:
            body["compact"] = True
        try:
            resp = httpx.post(
                self._base_url,
                json=body,
                headers={
                    "Content-Type": "application/json",
                    "X-API-Key": self._api_key,
                },
                timeout=self._timeout,
            )
        except httpx.HTTPError as e:
            raise NuminosApiError(0, {"error": "network_error", "message": str(e)}) from e
        return handle_response(resp)

    # --- Core western numbers ------------------------------------------

    def life_path(self, birth_date: str) -> Any:
        return self._call("life-path", {"birthDate": birth_date})

    def destiny(self, full_name: str) -> Any:
        return self._call("destiny", {"fullName": full_name})

    def soul_urge(self, full_name: str) -> Any:
        return self._call("soul-urge", {"fullName": full_name})

    def personality(self, full_name: str) -> Any:
        return self._call("personality", {"fullName": full_name})

    def birthday(self, birth_date: str) -> Any:
        return self._call("birthday", {"birthDate": birth_date})

    def personal_year(self, birth_date: str, target_year: Optional[int] = None) -> Any:
        params: Dict[str, Any] = {"birthDate": birth_date}
        if target_year is not None:
            params["targetYear"] = target_year
        return self._call("personal-year", params)

    # --- Combined and karmic -------------------------------------------

    def karmic_debt(self, birth_date: str, full_name: str) -> Any:
        return self._call("karmic-debt", {"birthDate": birth_date, "fullName": full_name})

    def master_numbers(self, birth_date: str, full_name: str) -> Any:
        return self._call("master-numbers", {"birthDate": birth_date, "fullName": full_name})

    def pinnacles(self, birth_date: str) -> Any:
        return self._call("pinnacles", {"birthDate": birth_date})

    # --- Text-based traditions -----------------------------------------

    def chaldean(self, full_name: str) -> Any:
        return self._call("chaldean", {"fullName": full_name})

    def gematria(self, text: str) -> Any:
        return self._call("gematria", {"text": text})

    def lo_shu_grid(self, birth_date: str) -> Any:
        return self._call("lo-shu-grid", {"birthDate": birth_date})

    def vortex(self, number: int) -> Any:
        return self._call("vortex", {"number": number})

    # --- Composite and astrological -------------------------------------

    def full_profile(self, full_name: str, birth_date: str, **kwargs: Any) -> Any:
        return self._call("full-profile", {"fullName": full_name, "birthDate": birth_date, **kwargs})

    def ephemeris(self, birth_date: str, birth_time: str, birth_latitude: float,
                  birth_longitude: float, **kwargs: Any) -> Any:
        return self._call("ephemeris", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })

    def panchanga(self, birth_date: str, birth_time: str, birth_latitude: float,
                  birth_longitude: float, **kwargs: Any) -> Any:
        return self._call("panchanga", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })

    def chart_d1(self, birth_date: str, birth_time: str, birth_latitude: float,
                 birth_longitude: float, **kwargs: Any) -> Any:
        return self._call("chart-d1", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })
