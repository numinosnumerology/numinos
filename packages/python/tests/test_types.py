"""The package is typed (py.typed): check it the way a strict user would."""

import inspect
import subprocess
import sys
from pathlib import Path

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
"""
BAD = """
from numinos import NuminosClient
client = NuminosClient("nmk_x")
client.life_path(1990)
client.life_path("1990-05-15")["lifePathNumber"]
client.ephemeris("1990-05-15", "14:30", 1.0, 1.0, ayanamsa="raman")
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
    assert lines == {4, 5, 6}


def test_sync_and_async_clients_have_the_same_methods():
    def api(cls):
        return {n: str(inspect.signature(f)) for n, f in inspect.getmembers(cls, inspect.isfunction)
                if not n.startswith("_") and n not in ("close", "aclose")}
    assert api(NuminosClient) == api(AsyncNuminosClient)
    assert len(api(NuminosClient)) == 17 + 4  # endpoints, call, balance, recharge, payment_status
