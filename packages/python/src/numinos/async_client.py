"""Async NUMINOS client (httpx.AsyncClient). Mirrors NuminosClient method-for-method."""

from typing import Any, Dict, Optional

import httpx

from .client import DEFAULT_BASE_URL
from .errors import NuminosApiError
from .response import handle_response


class AsyncNuminosClient:
    """Async client. Same constructor and methods as ``NuminosClient``; every
    call returns an awaitable. Usable as an async context manager."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        compact: bool = False,
        timeout: float = 30.0,
    ):
        if not api_key:
            raise ValueError("AsyncNuminosClient requires an API key. Get one at https://www.numinosnumerology.com/account")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._compact = compact
        self._timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self) -> "AsyncNuminosClient":
        self._client = httpx.AsyncClient(timeout=self._timeout)
        return self

    async def __aexit__(self, *exc: Any) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    async def _call(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        body: Dict[str, Any] = {"endpoint": endpoint, **(params or {})}
        if self._compact:
            body["compact"] = True
        headers = {"Content-Type": "application/json", "X-API-Key": self._api_key}
        try:
            if self._client is not None:
                resp = await self._client.post(self._base_url, json=body, headers=headers)
            else:
                async with httpx.AsyncClient(timeout=self._timeout) as c:
                    resp = await c.post(self._base_url, json=body, headers=headers)
        except httpx.HTTPError as e:
            raise NuminosApiError(0, {"error": "network_error", "message": str(e)}) from e
        return handle_response(resp)

    # --- Core western numbers ------------------------------------------

    async def life_path(self, birth_date: str) -> Any:
        return await self._call("life-path", {"birthDate": birth_date})

    async def destiny(self, full_name: str) -> Any:
        return await self._call("destiny", {"fullName": full_name})

    async def soul_urge(self, full_name: str) -> Any:
        return await self._call("soul-urge", {"fullName": full_name})

    async def personality(self, full_name: str) -> Any:
        return await self._call("personality", {"fullName": full_name})

    async def birthday(self, birth_date: str) -> Any:
        return await self._call("birthday", {"birthDate": birth_date})

    async def personal_year(self, birth_date: str, target_year: Optional[int] = None) -> Any:
        params: Dict[str, Any] = {"birthDate": birth_date}
        if target_year is not None:
            params["targetYear"] = target_year
        return await self._call("personal-year", params)

    # --- Combined and karmic -------------------------------------------

    async def karmic_debt(self, birth_date: str, full_name: str) -> Any:
        return await self._call("karmic-debt", {"birthDate": birth_date, "fullName": full_name})

    async def master_numbers(self, birth_date: str, full_name: str) -> Any:
        return await self._call("master-numbers", {"birthDate": birth_date, "fullName": full_name})

    async def pinnacles(self, birth_date: str) -> Any:
        return await self._call("pinnacles", {"birthDate": birth_date})

    # --- Text-based traditions -----------------------------------------

    async def chaldean(self, full_name: str) -> Any:
        return await self._call("chaldean", {"fullName": full_name})

    async def gematria(self, text: str) -> Any:
        return await self._call("gematria", {"text": text})

    async def lo_shu_grid(self, birth_date: str) -> Any:
        return await self._call("lo-shu-grid", {"birthDate": birth_date})

    async def vortex(self, number: int) -> Any:
        return await self._call("vortex", {"number": number})

    # --- Composite and astrological -------------------------------------

    async def full_profile(self, full_name: str, birth_date: str, **kwargs: Any) -> Any:
        return await self._call("full-profile", {"fullName": full_name, "birthDate": birth_date, **kwargs})

    async def ephemeris(self, birth_date: str, birth_time: str, birth_latitude: float,
                        birth_longitude: float, **kwargs: Any) -> Any:
        return await self._call("ephemeris", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })

    async def panchanga(self, birth_date: str, birth_time: str, birth_latitude: float,
                        birth_longitude: float, **kwargs: Any) -> Any:
        return await self._call("panchanga", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })

    async def chart_d1(self, birth_date: str, birth_time: str, birth_latitude: float,
                       birth_longitude: float, **kwargs: Any) -> Any:
        return await self._call("chart-d1", {
            "birthDate": birth_date, "birthTime": birth_time,
            "birthLatitude": birth_latitude, "birthLongitude": birth_longitude, **kwargs,
        })
