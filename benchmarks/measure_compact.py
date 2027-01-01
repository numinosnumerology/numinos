#!/usr/bin/env python3
"""Measure how much compact mode saves, per endpoint, against the live API.

Needs NUMINOS_API_KEY in the environment. Sends two requests per endpoint.
Counts tokens when tiktoken is installed (pip install tiktoken).

Usage:
  python3 benchmarks/measure_compact.py                    # all endpoints
  python3 benchmarks/measure_compact.py full-profile destiny
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from run_eval import call_api

CASES = Path(__file__).resolve().parents[1] / "packages" / "contract-cases.json"


def main() -> int:
    key = os.environ.get("NUMINOS_API_KEY")
    if not key:
        print("Set NUMINOS_API_KEY in the environment.")
        return 1
    bodies: dict[str, dict] = {}
    for case in json.loads(CASES.read_text(encoding="utf-8"))["cases"]:
        body = {k: v for k, v in case["request"].items() if k != "compact"}
        bodies.setdefault(body["endpoint"], body)
    wanted = sys.argv[1:] or list(bodies)
    unknown = [name for name in wanted if name not in bodies]
    if unknown:
        print(f"Unknown endpoint: {', '.join(unknown)}")
        return 1
    try:
        import tiktoken

        encoder = tiktoken.get_encoding("o200k_base")
    except ImportError:
        encoder = None
        print("tiktoken is not installed: counting characters only.")
    print(f"LIVE: {2 * len(wanted)} requests, at most ${2 * len(wanted) * 0.04:.2f} with an agent key.\n")

    print("| Endpoint | Unit | Full | Compact | Saved |\n|---|---|---:|---:|---:|")
    for name in wanted:
        texts = []
        for extra in ({}, {"compact": True}):
            status, answer = call_api({**bodies[name], **extra}, key)
            if status != 200:
                print(f"{name}: status {status} ({answer.get('error')}). Stopped.")
                return 1
            texts.append(json.dumps(answer, ensure_ascii=False, separators=(",", ":")))
        sizes = [("characters", [len(t) for t in texts])]
        if encoder:
            sizes.append(("tokens", [len(encoder.encode(t)) for t in texts]))
        for unit, (full, compact) in sizes:
            print(f"| `{name}` | {unit} | {full} | {compact} | {100 * (full - compact) / full:.0f}% |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
