"""Asynchronous (asyncio) NUMINOS client."""

import asyncio
import time
from types import TracebackType
from typing import Any, Dict, Mapping, Optional, Type, cast

import httpx

from . import types as t
from ._core import DEFAULT_BASE_URL, Core, Request, check_recharged, unwrap
from ._validate import check_params
from .errors import NuminosApiError


class AsyncNuminosClient(Core):
    """Asynchronous (asyncio) client for the 17 NUMINOS REST endpoints.

    Keeps connections open between calls: use it as ``async with AsyncNuminosClient(key) as
    client`` or call ``aclose()``, and create one per event loop.

    Args:
        api_key: ``nmk_`` (plan) or ``nag_`` (agent) key. Required.
        base_url: override the production endpoint (tests, proxies). Must use https.
        compact: send ``"compact": true`` on every call. Results then use shorter field
            names, so the documented result types no longer apply.
        timeout: seconds allowed for each attempt (default 30).
        max_retries: extra attempts after a failure that cannot have been charged
            (default 2, 0 turns retries off).
        retry_unknown_outcome: also retry when the server may already have processed the
            call (timeout, dropped connection, HTTP 500, 502 or 504). Each attempt may
            then be billed. Default False.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        compact: bool = False,
        timeout: float = 30.0,
        max_retries: int = 2,
        retry_unknown_outcome: bool = False,
    ):
        super().__init__(api_key, base_url, compact, timeout, max_retries, retry_unknown_outcome)
        self._http = httpx.AsyncClient(**self._http_options())

    async def aclose(self) -> None:
        """Close the connection pool. Not needed inside ``async with``."""
        await self._http.aclose()

    async def __aenter__(self) -> "AsyncNuminosClient":
        return self

    async def __aexit__(
        self, exc_type: Optional[Type[BaseException]], exc: Optional[BaseException], tb: Optional[TracebackType],
    ) -> None:
        await self.aclose()

    async def _send(self, request: Request) -> Dict[str, Any]:
        attempt = 0
        while True:
            try:
                return await self._attempt(request)
            except NuminosApiError as error:
                wait = self._retry_wait(error, attempt, request)
                if wait is None:
                    raise
            await asyncio.sleep(wait)
            attempt += 1

    async def _attempt(self, request: Request) -> Dict[str, Any]:
        deadline = time.monotonic() + request.timeout
        content = bytearray()
        try:
            async with self._http.stream(
                request.method, request.url, content=request.content, headers=request.headers, timeout=request.timeout,
            ) as response:
                # httpx limits the gap between chunks, not the total: a trickling body needs this check.
                async for chunk in response.aiter_bytes():
                    content += chunk
                    if time.monotonic() > deadline:
                        raise httpx.ReadTimeout("total time exceeded")
        except httpx.HTTPError as error:
            raise self._transport_error(error, request) from error
        return self._parse(response.status_code, response.headers, bytes(content), request)

    async def call(self, endpoint: str, params: Optional[Mapping[str, Any]] = None, *,
             timeout: Optional[float] = None, idempotency_key: Optional[str] = None) -> Any:
        """Raw call without input checks. ``params`` uses the API's own names (``birthDate``).

        Prefer the typed methods; use this for endpoints or parameters added after
        this SDK version, or to set a timeout for one call.
        """
        return unwrap(await self._send(self._calculation(endpoint, params or {}, timeout, idempotency_key)))

    # --- Core western numbers ----------------------------------------

    async def life_path(self, birth_date: str) -> t.LifePathResult:
        """Life Path number. ``birth_date`` is ``YYYY-MM-DD``."""
        return cast(t.LifePathResult, await self.call("life-path", check_params(birth_date=birth_date)))

    async def destiny(self, full_name: str) -> t.NameResult:
        """Destiny (Expression) number from the full birth name."""
        return cast(t.NameResult, await self.call("destiny", check_params(full_name=full_name)))

    async def soul_urge(self, full_name: str) -> t.NameResult:
        """Soul Urge (Heart's Desire), from the vowels."""
        return cast(t.NameResult, await self.call("soul-urge", check_params(full_name=full_name)))

    async def personality(self, full_name: str) -> t.NameResult:
        """Personality number, from the consonants."""
        return cast(t.NameResult, await self.call("personality", check_params(full_name=full_name)))

    async def birthday(self, birth_date: str) -> t.BirthdayResult:
        """Birthday number, from the day of birth."""
        return cast(t.BirthdayResult, await self.call("birthday", check_params(birth_date=birth_date)))

    async def personal_year(self, birth_date: str, target_year: Optional[int] = None) -> t.PersonalYearResult:
        """Without ``target_year`` the server uses the current year, so results change every January."""
        return cast(t.PersonalYearResult, await self.call("personal-year", check_params(
            birth_date=birth_date, target_year=target_year)))

    # --- Combined and karmic -----------------------------------------

    async def karmic_debt(self, birth_date: str, full_name: str) -> t.KarmicDebtResult:
        return cast(t.KarmicDebtResult, await self.call("karmic-debt", check_params(
            birth_date=birth_date, full_name=full_name)))

    async def master_numbers(self, birth_date: str, full_name: str) -> t.MasterNumbersResult:
        return cast(t.MasterNumbersResult, await self.call("master-numbers", check_params(
            birth_date=birth_date, full_name=full_name)))

    async def pinnacles(self, birth_date: str) -> t.PinnaclesResult:
        return cast(t.PinnaclesResult, await self.call("pinnacles", check_params(birth_date=birth_date)))

    # --- Text and number traditions ----------------------------------

    async def chaldean(self, full_name: str) -> t.NameResult:
        return cast(t.NameResult, await self.call("chaldean", check_params(full_name=full_name)))

    async def gematria(self, text: str) -> t.GematriaResult:
        return cast(t.GematriaResult, await self.call("gematria", check_params(text=text)))

    async def lo_shu_grid(self, birth_date: str) -> t.LoShuGridResult:
        return cast(t.LoShuGridResult, await self.call("lo-shu-grid", check_params(birth_date=birth_date)))

    async def vortex(self, number: int) -> t.VortexResult:
        return cast(t.VortexResult, await self.call("vortex", check_params(number=number)))

    # --- Composite and astrological ----------------------------------

    async def full_profile(self, full_name: str, birth_date: str, *,
                           target_year: Optional[int] = None) -> t.FullProfileResult:
        """The 11 single-endpoint number results for one person, in one call."""
        return cast(t.FullProfileResult, await self.call("full-profile", check_params(
            full_name=full_name, birth_date=birth_date, target_year=target_year)))

    async def ephemeris(
        self, birth_date: str, birth_time: str, birth_latitude: float, birth_longitude: float, *,
        birth_timezone: str, ayanamsa_name: Optional[str] = None,
        house_system: Optional[str] = None, node_type: Optional[str] = None,
    ) -> t.EphemerisResult:
        """Planetary positions. Local birth time; ``birth_timezone`` is its IANA name, or ``UTC``."""
        return cast(t.EphemerisResult, await self.call("ephemeris", check_params(
            birth_date=birth_date, birth_time=birth_time, birth_latitude=birth_latitude,
            birth_longitude=birth_longitude, birth_timezone=birth_timezone, ayanamsa_name=ayanamsa_name,
            house_system=house_system, node_type=node_type)))

    async def panchanga(
        self, birth_date: str, birth_time: str, birth_latitude: float, birth_longitude: float, *,
        birth_timezone: str, ayanamsa_name: Optional[str] = None,
        house_system: Optional[str] = None, node_type: Optional[str] = None,
    ) -> t.PanchangaResult:
        """Vedic almanac for the moment of birth. Local birth time; ``birth_timezone`` is its IANA name, or ``UTC``."""
        return cast(t.PanchangaResult, await self.call("panchanga", check_params(
            birth_date=birth_date, birth_time=birth_time, birth_latitude=birth_latitude,
            birth_longitude=birth_longitude, birth_timezone=birth_timezone, ayanamsa_name=ayanamsa_name,
            house_system=house_system, node_type=node_type)))

    async def chart_d1(
        self, birth_date: str, birth_time: str, birth_latitude: float, birth_longitude: float, *,
        birth_timezone: str, ayanamsa_name: Optional[str] = None,
        house_system: Optional[str] = None, node_type: Optional[str] = None,
    ) -> t.ChartD1Result:
        """Vedic birth chart (D1, rashi). Local birth time; ``birth_timezone`` is its IANA name, or ``UTC``."""
        return cast(t.ChartD1Result, await self.call("chart-d1", check_params(
            birth_date=birth_date, birth_time=birth_time, birth_latitude=birth_latitude,
            birth_longitude=birth_longitude, birth_timezone=birth_timezone, ayanamsa_name=ayanamsa_name,
            house_system=house_system, node_type=node_type)))

    # --- Agent payments (nag_ keys) ----------------------------------

    async def balance(self, *, timeout: Optional[float] = None) -> t.AgentBalance:
        """Credit left on this agent key. Costs nothing."""
        return cast(t.AgentBalance, await self._send(self._free_get("/balance", timeout)))

    async def recharge(self, option: Optional[str] = None, *, amount_cents: Optional[int] = None,
                 timeout: Optional[float] = None, idempotency_key: Optional[str] = None) -> t.RechargeResult:
        """Buy credit: CHARGES THE SAVED CARD.

        ``option`` is ``"small"``, ``"medium"`` or ``"large"``. Runs only when you call it,
        and is never retried for you. If it fails with ``outcome_unknown``, call it again
        with ``idempotency_key=error.idempotency_key`` so a payment that did go through is
        not repeated.
        """
        request = self._recharge_request(option, amount_cents, timeout, idempotency_key)
        return cast(t.RechargeResult, check_recharged(await self._send(request), request))

    async def payment_status(self, payment_intent_id: str, *, timeout: Optional[float] = None) -> t.PaymentStatus:
        """State of an earlier recharge. Costs nothing."""
        return cast(t.PaymentStatus, await self._send(self._status_request(payment_intent_id, timeout)))
