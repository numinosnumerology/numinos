"""The package is typed (py.typed): check it the way a strict user would."""

import inspect
import json
import subprocess
import sys
from pathlib import Path
from typing import Union, get_args, get_origin, get_type_hints

import pytest

from numinos import AsyncNuminosClient, NuminosClient

ROOT = Path(__file__).parents[1]

GOOD = """
from numinos import AsyncNuminosClient, NuminosClient
client = NuminosClient("nmk_x")
number: int = client.life_path("1990-05-15")["breakdown"]["year"]
letter: str = client.destiny("Ada")["breakdown"][0]["letter"]
async def main() -> int:
    async with AsyncNuminosClient("nmk_x") as c:
        return (await c.vortex(7))["root"]
ascendant: float = client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, birth_timezone="UTC")["houses"]["ascendant"]
"""
BAD = """
from numinos import NuminosClient
client = NuminosClient("nmk_x")
client.life_path(1990)
client.life_path("1990-05-15")["lifePathNumber"]
client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, birth_timezone="UTC", ayanamsa="raman")
client.panchanga("1990-05-15", "14:30", 1.0, 1.0)
"""


def mypy(*args):
    return subprocess.run([sys.executable, "-m", "mypy", "--strict", "--no-incremental", *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True)


def test_source_and_consumer_code_pass_strict_checks(tmp_path):
    (tmp_path / "good.py").write_text(GOOD)
    result = mypy("src", tmp_path / "good.py")
    assert result.returncode == 0, result.stdout + result.stderr


def test_mistakes_are_caught(tmp_path):
    (tmp_path / "bad.py").write_text(BAD)
    lines = {int(l.rsplit("bad.py:", 1)[1].split(":")[0]) for l in mypy(tmp_path / "bad.py").stdout.splitlines()
             if "bad.py:" in l and " error:" in l}
    assert lines == {4, 5, 6, 7}


def test_sync_and_async_clients_have_the_same_methods():
    def api(cls):
        return {n: str(inspect.signature(f)) for n, f in inspect.getmembers(cls, inspect.isfunction)
                if not n.startswith("_") and n not in ("close", "aclose")}
    assert api(NuminosClient) == api(AsyncNuminosClient)
    assert len(api(NuminosClient)) == 17 + 4  # endpoints, call, balance, recharge, payment_status


BENCHMARKS = ROOT.parents[1] / "benchmarks"
VECTORS = json.loads((BENCHMARKS / "golden-vectors.json").read_text(encoding="utf-8"))["vectors"]
RECORDED = json.loads((BENCHMARKS / "fixtures.json").read_text(encoding="utf-8"))
ANSWERED = [v for v in VECTORS if "endpoint" in v and not v["params"].get("compact")
            and RECORDED[v["id"]]["status"] == 200]


def mismatches(value, hint, path="result"):
    if get_origin(hint) is Union:  # Optional[X]
        return [] if value is None else mismatches(value, get_args(hint)[0], path)
    if get_origin(hint) is list:
        return [m for i, item in enumerate(value) for m in mismatches(item, get_args(hint)[0], f"{path}[{i}]")]
    if get_origin(hint) is dict:
        return [m for k, item in value.items() for m in mismatches(item, get_args(hint)[1], f"{path}.{k}")]
    if hasattr(hint, "__total__"):  # TypedDict
        fields = get_type_hints(hint)
        if not isinstance(value, dict) or not hint.__required_keys__ <= set(value) <= set(fields):
            return [f"{path}: {value!r} does not have exactly the fields {sorted(fields)}"]
        return [m for k, item in value.items() for m in mismatches(item, fields[k], f"{path}.{k}")]
    accepted = (int, float) if hint is float else hint
    good = isinstance(value, accepted) and (hint is bool or not isinstance(value, bool))
    return [] if good else [f"{path}: {value!r} is not {hint}"]


def test_every_endpoint_has_a_recorded_answer():
    assert len({v["endpoint"] for v in ANSWERED}) == 17


@pytest.mark.parametrize("vector", ANSWERED, ids=lambda v: v["id"])
def test_types_match_what_the_live_api_answered(vector):
    method = vector["endpoint"].replace("-", "_")
    returned = get_type_hints(getattr(NuminosClient, method))["return"]
    assert mismatches(RECORDED[vector["id"]]["response"]["result"], returned) == []
