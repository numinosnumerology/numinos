"""Compatibility Checker Example — compare two people with the numinos Python SDK.

Dry-run (no key, mocked responses):
    python app.py --dry-run
Live (requires NUMINOS_API_KEY, nmk_...):
    python app.py
"""

import json
import sys

DRY_RUN = "--dry-run" in sys.argv

if not DRY_RUN:
    from numinos import NuminosClient  # pip install numinos (1 runtime dep: httpx)

# Mock responses shaped exactly like the production API (see docs/endpoints.md).
MOCK = {
    "Ada Lovelace": {"lifePath": {"number": 7}, "destiny": {"number": 6}, "soulUrge": {"number": 3}},
    "Charles Babbage": {"lifePath": {"number": 6}, "destiny": {"number": 4}, "soulUrge": {"number": 8}},
}


def profile(client, full_name: str, birth_date: str) -> dict:
    if DRY_RUN:
        return MOCK[full_name]
    return client.full_profile(full_name=full_name, birth_date=birth_date)


def main() -> None:
    client = NuminosClient(api_key or "unused", compact=True) if not DRY_RUN else None

    a = profile(client, "Ada Lovelace", "1815-12-10")
    b = profile(client, "Charles Babbage", "1791-12-26")

    print("Ada Lovelace      Life Path", a["lifePath"]["number"], "| Destiny", a["destiny"]["number"])
    print("Charles Babbage   Life Path", b["lifePath"]["number"], "| Destiny", b["destiny"]["number"])

    # Compatibility rule of thumb used by relationship apps: same number = mirror,
    # adjacent numbers = complementary. The dedicated MCP tool calculate_compatibility
    # returns a full resonance score, element balance, archetype match, and timing alignment.
    la, lb = a["lifePath"]["number"], b["lifePath"]["number"]
    if la == lb:
        verdict = "Mirror pairing — shared rhythm, shared friction."
    elif abs(la - lb) == 1:
        verdict = "Complementary pairing — each covers the other's blind spots."
    else:
        verdict = "Growth pairing — friction is the curriculum; pacing matters."
    print("\nPairing verdict (client-side heuristic on API numbers):", verdict)


def api_key() -> str:
    import os
    key = os.environ.get("NUMINOS_API_KEY", "")
    if not key:
        print("Set NUMINOS_API_KEY (nmk_...) or run with --dry-run.")
        sys.exit(1)
    return key


if __name__ == "__main__":
    main()
