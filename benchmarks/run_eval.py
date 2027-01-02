#!/usr/bin/env python3
"""NUMINOS Deterministic Edge-Case Suite runner.

Two modes:
  --mocked   Replays recorded fixtures (no network, no key). Used in CI.
  (default)  LIVE mode against production. Requires NUMINOS_API_KEY in the
             environment. The key is read from env only; it is never logged,
             echoed, or written to disk by this script.

Honesty contract:
  - Reports measured pass/fail per vector. No derived or simulated claims.
  - verified:true means the live API returned the expected values. Every live run
    with --update-verified sets the flag from what it saw, in both directions.
  - Vectors with verified:false fail live. They are reported as KNOWN in mocked
    mode, and block every release (scripts/check-repo.py --release).

Exit code: 0 if all *verified* vectors pass (mocked mode) or all vectors pass
(live mode); 1 otherwise.

Usage:
  NUMINOS_API_KEY=nmk_... python3 benchmarks/run_eval.py
  python3 benchmarks/run_eval.py --mocked
  NUMINOS_API_KEY=nmk_... python3 benchmarks/run_eval.py --record   # also save fixtures
  NUMINOS_API_KEY=nmk_... python3 benchmarks/run_eval.py --update-verified
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
VECTORS_PATH = HERE / "golden-vectors.json"
FIXTURES_PATH = HERE / "fixtures.json"
API_URL = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api"
MCP_URL = API_URL.replace("numinos-api", "numinos-mcp")


def deep_get(obj: dict, dotted: str):
    cur = obj
    for part in dotted.split("."):
        if isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
            continue
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def call_api(body: dict, api_key: str | None, timeout: float = 30.0) -> tuple[int, dict]:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8", errors="replace"))


def call_tool(name: str, arguments: dict, api_key: str | None, timeout: float = 30.0) -> tuple[int, dict]:
    """Calls one MCP tool and returns (status, {"result": ...}), the shape REST answers have."""
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if api_key:
        headers.update({"X-API-Key": api_key})
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
    req = urllib.request.Request(MCP_URL, data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            answer = json.loads(resp.read())["result"]
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", errors="replace")[:300]}
    content = json.loads(answer["content"][0]["text"])
    return (400, content) if answer.get("isError") else (200, {"result": content})


def check_vector(vec: dict, status: int, response: dict) -> list[str]:
    failures = []
    expected_status = vec.get("expectedStatus", 200)
    if status != expected_status:
        failures.append(f"status {status} != expected {expected_status}")
        return failures
    for path, want in vec.get("expected", {}).items():
        got = deep_get(response, path)
        if got != want:
            failures.append(f"{path}: got {got!r}, expected {want!r}")
    for path, want in vec.get("expectedPrefix", {}).items():
        got = deep_get(response, path)
        if not str(got).startswith(want):
            failures.append(f"{path}: got {got!r}, expected it to start with {want!r}")
    for path, (want, tolerance) in vec.get("expectedNear", {}).items():
        got = deep_get(response, path)
        # Shortest way round the circle: 359.99 and 0.01 degrees are neighbours.
        if not isinstance(got, (int, float)) or abs((got - want + 180) % 360 - 180) > tolerance:
            failures.append(f"{path}: got {got!r}, expected {want} within {tolerance} degrees")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mocked", action="store_true", help="replay fixtures instead of calling the API")
    parser.add_argument("--update-verified", action="store_true",
                        help="live mode only: set each verified flag to what this run saw")
    parser.add_argument("--record", action="store_true",
                        help="live mode only: save responses to fixtures.json for future --mocked runs")
    parser.add_argument("--only", help="run a single vector id")
    args = parser.parse_args()

    vectors = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    if args.only:
        vectors["vectors"] = [v for v in vectors["vectors"] if v["id"] == args.only]
        if not vectors["vectors"]:
            print(f"no vector with id {args.only!r}")
            return 1

    fixtures = json.loads(FIXTURES_PATH.read_text(encoding="utf-8")) if FIXTURES_PATH.exists() else {}

    api_key = os.environ.get("NUMINOS_API_KEY")
    if not args.mocked and not api_key:
        print("LIVE mode requires NUMINOS_API_KEY in the environment (never pass keys on the command line).")
        return 1

    if not args.mocked:
        n = len(vectors["vectors"])
        print(f"LIVE: {n} requests, at most ${n * 0.04:.2f} with an agent key. Nothing is retried or recharged.")
    if args.only and (args.record or args.update_verified):
        print("--only cannot be combined with --record or --update-verified: it would drop the other vectors")
        return 1

    # Starts empty, so answers of vectors that no longer exist do not linger.
    recorded: dict = {}
    passed = failed = known = skipped = 0
    for vec in vectors["vectors"]:
        vid = vec["id"]
        if args.mocked:
            fixture = fixtures.get(vid)
            if fixture is None:
                print(f"[SKIP] {vid}: no fixture recorded yet (run a live pass first)")
                skipped += 1
                continue
            failures = check_vector(vec, fixture["status"], fixture["response"])
        else:
            key = vec.get("sendApiKey", api_key)
            if "tool" in vec:
                status, response = call_tool(vec["tool"], vec["params"], key)
            else:
                status, response = call_api({"endpoint": vec["endpoint"], **vec["params"]}, key)
            failures = check_vector(vec, status, response)
            if args.update_verified:
                vec["verified"] = not failures
            if args.record:
                recorded[vid] = {"status": status, "response": response}
        if failures and args.mocked and vec.get("verified") is not True:
            known += 1
            print(f"[KNOWN] {vid}: {vec.get('knownIssue', 'not verified live')}")
        elif failures:
            failed += 1
            print(f"[FAIL] {vid}: " + "; ".join(failures))
        else:
            passed += 1
            print(f"[PASS] {vid}")

    print(f"\n{passed} passed, {failed} failed, {known} known live issues, {skipped} skipped (no fixture)")
    if passed + failed + known == 0:
        msg = f"no calculation was checked: all {skipped} vectors lack a recorded fixture"
        print(f"::warning title=Benchmarks verified nothing::{msg}" if os.environ.get("GITHUB_ACTIONS") else f"WARNING: {msg}")

    if args.update_verified and not args.mocked:
        vectors["meta_last_live_run"] = {"date": __import__("datetime").date.today().isoformat(),
                                         "passed": passed, "failed": failed}
        VECTORS_PATH.write_text(json.dumps(vectors, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"updated {VECTORS_PATH} verified flags")

    if args.record and not args.mocked:
        FIXTURES_PATH.write_text(json.dumps(recorded, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"recorded {len(recorded)} fixtures to {FIXTURES_PATH}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
