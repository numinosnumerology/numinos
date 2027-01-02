"""Tests for sync + async clients using respx-mocked httpx (no network, no engine code)."""

import httpx
import pytest
import respx

from numinos import AsyncNuminosClient, NuminosApiError, NuminosClient, RECHARGE_OPTIONS

BASE = "https://example.test/api"


@respx.mock
def test_sync_call_sends_endpoint_and_key():
    route = respx.post(BASE).mock(return_value=httpx.Response(200, json={"result": {"lifePathNumber": 7}}))
    client = NuminosClient("nmk_test", base_url=BASE)
    out = client.life_path("1990-05-15")
    assert out == {"lifePathNumber": 7}
    sent = route.calls.last.request.read()
    assert b"life-path" in sent
    assert route.calls.last.request.headers["X-API-Key"] == "nmk_test"


@respx.mock
def test_default_addresses():
    api = respx.post("https://www.numinosnumerology.com/api/v1").mock(
        return_value=httpx.Response(200, json={"result": {}}))
    pay = respx.get("https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/balance").mock(
        return_value=httpx.Response(200, json={"total_calls_available": 5}))
    with NuminosClient("nag_test") as client:
        client.life_path("1990-05-15")
        client.balance()
    assert api.call_count == pay.call_count == 1


@respx.mock
def test_sync_compact_flag():
    route = respx.post(BASE).mock(return_value=httpx.Response(200, json={"result": {}}))
    client = NuminosClient("nmk_test", base_url=BASE, compact=True)
    client.destiny("Ada Lovelace")
    assert b"compact" in route.calls.last.request.read()


@respx.mock
def test_sync_error_parses_code_and_retry_after():
    respx.post(BASE).mock(return_value=httpx.Response(
        429, json={"error": "rate_limited", "message": "Slow down"}, headers={"Retry-After": "3600"}))
    client = NuminosClient("nmk_test", base_url=BASE)
    with pytest.raises(NuminosApiError) as exc:
        client.life_path("1990-05-15")
    assert exc.value.status == 429
    assert exc.value.code == "rate_limited"
    assert exc.value.retry_after_seconds == 3600


@respx.mock
def test_sync_402_flag():
    respx.post(BASE).mock(return_value=httpx.Response(
        402, json={"error": "insufficient_credits", "message": "Recharge required"}))
    client = NuminosClient("nag_test", base_url=BASE)
    with pytest.raises(NuminosApiError) as exc:
        client.life_path("1990-05-15")
    assert exc.value.is_payment_required is True


@respx.mock
async def test_async_client():
    route = respx.post(BASE).mock(return_value=httpx.Response(200, json={"result": {"number": 3}}))
    async with AsyncNuminosClient("nmk_test", base_url=BASE) as client:
        out = await client.chaldean("Ada Lovelace")
    assert out == {"number": 3}
    assert route.calls.last.request.headers["X-API-Key"] == "nmk_test"


def test_recharge_options_match_published_pricing():
    assert RECHARGE_OPTIONS == {
        "small": {"usd": 5, "calls": 125},
        "medium": {"usd": 20, "calls": 500},
        "large": {"usd": 50, "calls": 1250},
    }


def test_empty_key_rejected():
    with pytest.raises(ValueError):
        NuminosClient("")
    with pytest.raises(ValueError):
        AsyncNuminosClient("")
