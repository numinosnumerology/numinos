#!/usr/bin/env python3
"""Check that REST and MCP give the same numbers for the same person.

Both are served by NUMINOS, so a different answer means one of them is wrong.
Live only: about 20 calls per person. NUMINOS_API_KEY is read from the
environment and never printed.

  python3 benchmarks/check_parity.py

Exit code: 0 when everything agrees, 1 otherwise.
"""
import json
import os
import sys

from run_eval import call_api, call_tool, deep_get

TARGET_YEAR = 2027
PLACE = {"birthTime": "14:30", "birthLatitude": 40.7128, "birthLongitude": -74.006, "birthTimezone": "America/New_York"}
PEOPLE = [
    {"fullName": "Ada Lovelace", "birthDate": "1990-05-15"},
    {"fullName": "Quincy Xu", "birthDate": "1941-03-13"},
    {"fullName": "Yvonne Key", "birthDate": "1975-04-13"},
    {"fullName": "José Álvarez", "birthDate": "1992-11-29"},
]


def numbers(items):
    return sorted({i["number"] if isinstance(i, dict) else i for i in items or []})


# endpoint, tool, fields to send, how to read the same value from each answer
CHECKS = [
    ("life-path", "calculate_life_path", ["birthDate"], "reduced", "lifePath"),
    ("destiny", "calculate_destiny", ["fullName"], "reduced", "reduced"),
    ("soul-urge", "calculate_soul_urge", ["fullName"], "reduced", "reduced"),
    ("personality", "calculate_personality", ["fullName"], "reduced", "reduced"),
    ("chaldean", "calculate_chaldean", ["fullName", "birthDate"], "total", "name.raw"),
    ("personal-year", "calculate_personal_year", ["birthDate", "targetYear"], "personalYear", ""),
    ("pinnacles", "calculate_pinnacles", ["birthDate"], "pinnacles", "pinnacles"),
    ("karmic-debt", "detect_karmic_debt", ["birthDate", "fullName"], "debts", "debts"),
    ("master-numbers", "find_master_numbers", ["birthDate", "fullName"], "masters", "masters"),
    ("chart-d1", "calculate_chart_d1", ["birthDate", *PLACE], "ascendant.longitude", "ascendant.longitude"),
]


def read(answer, path):
    value = deep_get(answer, path) if path else answer
    if isinstance(value, list):
        # Cycles are ordered; debts and masters are sets with different labels per surface.
        return [i["number"] if isinstance(i, dict) else i for i in value] if path == "pinnacles" else numbers(value)
    return round(value, 3) if isinstance(value, float) else value


def main():
    key = os.environ.get("NUMINOS_API_KEY")
    if not key:
        print("Set NUMINOS_API_KEY in the environment.")
        return 1
    differences = 0
    for person in PEOPLE:
        known = {**person, **PLACE, "targetYear": TARGET_YEAR}
        for endpoint, tool, fields, rest_path, mcp_path in CHECKS:
            sent = {name: known[name] for name in fields}
            # REST chaldean takes the name only.
            rest_sent = {k: v for k, v in sent.items() if endpoint != "chaldean" or k == "fullName"}
            _, answer = call_api({"endpoint": endpoint, **rest_sent}, key)
            rest = read(answer.get("result", {}), rest_path)
            _, answer = call_tool(tool, sent, key)
            mcp = read(answer.get("result", {}), mcp_path)
            if rest != mcp or rest is None:
                differences += 1
                print(f"[DIFF] {endpoint} {json.dumps(sent, ensure_ascii=False)}: REST {rest!r}, MCP {mcp!r}")
    total = len(PEOPLE) * len(CHECKS)
    print(f"\n{total - differences} of {total} agree")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
