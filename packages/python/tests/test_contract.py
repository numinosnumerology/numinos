"""The TypeScript SDK runs the same file, so the two cannot drift apart."""

import json
import re
from pathlib import Path

import httpx
import pytest
import respx

from numinos import AsyncNuminosClient, NuminosClient, NuminosValidationError

CONTRACT = json.loads((Path(__file__).parents[2] / "contract-cases.json").read_text(encoding="utf-8"))
BASE = "https://example.test/api"


def snake(name):
    return re.sub(r"([A-Z]|(?<=t)D1)", lambda m: "_" + m[1].lower(), name) if name != "chartD1" else "chart_d1"


def arguments(fields):
    return {snake(k): v for k, v in fields.items() if k != "endpoint"}


@pytest.mark.parametrize("case", CONTRACT["cases"], ids=lambda c: c["request"]["endpoint"])
async def test_request_and_result(case):
    expected = case.get("result", {"any": 1})
    with respx.mock:
        route = respx.post(BASE).mock(return_value=httpx.Response(200, json={"result": expected}))
        with NuminosClient("nmk_test", base_url=BASE) as client:
            assert getattr(client, snake(case["method"]))(**arguments(case["request"])) == expected
        async with AsyncNuminosClient("nmk_test", base_url=BASE) as client:
            assert await getattr(client, snake(case["method"]))(**arguments(case["request"])) == expected
        for call in route.calls:
            assert json.loads(call.request.content) == case["request"]
        assert route.call_count == 2


@pytest.mark.parametrize("case", CONTRACT["invalid"], ids=lambda c: f"{c['method']}-{c['field']}")
async def test_invalid_input_never_costs_a_call(case):
    with respx.mock:  # any request would fail the test: nothing is mocked
        with pytest.raises(NuminosValidationError) as exc:
            getattr(NuminosClient("nmk_test", base_url=BASE), snake(case["method"]))(**arguments(case["args"]))
        assert exc.value.field == snake(case["field"])
        async with AsyncNuminosClient("nmk_test", base_url=BASE) as client:
            with pytest.raises(NuminosValidationError):
                await getattr(client, snake(case["method"]))(**arguments(case["args"]))


def test_api_spelling_and_unknown_options_are_refused_not_ignored():
    client = NuminosClient("nmk_test", base_url=BASE)
    for wrong in ({"ayanamsa": "raman"}, {"ayanamsaName": "raman"}, {"birthTimezone": "Asia/Kolkata"}):
        with pytest.raises(TypeError):
            client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, **{"birth_timezone": "UTC", **wrong})


@pytest.mark.parametrize("bad", [True, None, "1", float("nan"), float("inf"), 1j])
def test_numbers_must_be_numbers(bad):
    with pytest.raises(NuminosValidationError):
        NuminosClient("nmk_test", base_url=BASE).ephemeris("1990-05-15", "14:30", bad, 1.0, birth_timezone="UTC")


def test_timezones_are_only_checked_by_name_where_python_has_the_data(monkeypatch):
    monkeypatch.setattr("numinos._validate._known_timezones", frozenset)  # as on Windows without tzdata
    with respx.mock:
        respx.post(BASE).mock(return_value=httpx.Response(200, json={"result": {}}))
        client = NuminosClient("nmk_test", base_url=BASE)
        client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, birth_timezone="Asia/Kolkata")
        with pytest.raises(NuminosValidationError):
            client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, birth_timezone="+05:30")
