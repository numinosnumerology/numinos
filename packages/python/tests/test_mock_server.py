"""examples/mock-server/server.py behaves like the API as far as the SDK can tell, and never invents a number."""

import importlib.util
import json
import threading
from pathlib import Path

import httpx
import pytest

from numinos import NuminosApiError, NuminosClient

spec = importlib.util.spec_from_file_location("mock_server", Path(__file__).parents[3] / "examples/mock-server/server.py")
mock_server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mock_server)
NEW_YORK = ("14:30", 40.7128, -74.006)


@pytest.fixture(params=[False, True], ids=["lenient", "strict"])
def server(request):
    running = mock_server.create_server(port=0, strict=request.param, quiet=True)
    thread = threading.Thread(target=running.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{running.server_address[1]}", request.param
    running.shutdown()
    running.server_close()


def test_recorded_answer_through_the_sdk(server):
    with NuminosClient("any", base_url=server[0] + "/numinos-api") as client:
        assert client.life_path("1970-02-27")["reduced"] == 1


def test_all_17_methods_answer_or_say_they_cannot(server):
    url, strict = server
    with NuminosClient("any", base_url=url + "/numinos-api") as client:
        date, name = "2001-02-03", "Nobody Recorded This"
        calls = [
            lambda: client.life_path(date), lambda: client.birthday(date), lambda: client.personal_year(date, 2030),
            lambda: client.pinnacles(date), lambda: client.lo_shu_grid(date), lambda: client.destiny(name),
            lambda: client.soul_urge(name), lambda: client.personality(name), lambda: client.chaldean(name),
            lambda: client.karmic_debt(date, name), lambda: client.master_numbers(date, name),
            lambda: client.full_profile(name, date), lambda: client.gematria(name), lambda: client.vortex(987654),
            lambda: client.ephemeris(date, *NEW_YORK, birth_timezone="America/New_York"),
            lambda: client.panchanga(date, *NEW_YORK, birth_timezone="America/New_York"),
            lambda: client.chart_d1(date, *NEW_YORK, birth_timezone="America/New_York"),
        ]
        assert len(calls) == 17
        for call in calls:
            if strict:
                with pytest.raises(NuminosApiError) as error:
                    call()
                assert error.value.status == 501
            else:
                assert call()


def test_an_example_says_so_and_shows_the_input_it_belongs_to(server):
    url, strict = server
    answer = httpx.post(url + "/numinos-api", headers={"X-API-Key": "any"},
                        json={"endpoint": "life-path", "birthDate": "2001-02-03"})
    if not strict:
        assert answer.headers["X-Numinos-Mock"] == "example"
        assert answer.json()["input"]["birthDate"] != "2001-02-03"


def test_refusals(server):
    url = server[0] + "/numinos-api"
    assert httpx.post(url, json={"endpoint": "life-path"}).status_code == 401
    key = {"X-API-Key": "any"}
    assert httpx.post(url, headers=key, json={"endpoint": "destiny"}).json()["error"] == "missing_required_param"
    assert httpx.post(url, headers=key, json={"endpoint": "nope"}).status_code == 400
    assert httpx.post(url, headers=key, content=b"{").status_code == 400


def test_402_then_recharge_then_success(server):
    with NuminosClient("nag_empty", base_url=server[0] + "/numinos-api") as client:
        with pytest.raises(NuminosApiError) as error:
            client.life_path("1970-02-27")
        assert error.value.status == 402
        assert client.balance()["calls_remaining"] == 0
        assert client.recharge("small")["calls_added"] == 125
        assert client.life_path("1970-02-27")["reduced"] == 1


def test_mcp(server):
    url, key = server[0] + "/numinos-mcp", {"X-API-Key": "any"}

    def call(method, **params):
        body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        return httpx.post(url, headers=key, json=body).json()["result"]

    assert call("initialize")["serverInfo"]["name"] == "numinos-mock"
    assert len(call("tools/list")["tools"]) == 46
    answer = call("tools/call", name="calculate_jyotisha", arguments={"birthDate": "1985-12-22"})
    assert json.loads(answer["content"][0]["text"])["dasha"][0]["planet"] == "Ketu"
    assert call("tools/call", name="calculate_abjad", arguments={"name": "x"})["isError"] is True
    assert httpx.post(url, json={"jsonrpc": "2.0", "method": "notifications/initialized"}).status_code == 202
