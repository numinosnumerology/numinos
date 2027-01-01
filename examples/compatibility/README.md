# Compatibility Checker Example

Compare two people's numerology using the `numinos` Python SDK (sync client, compact mode).

## Run it

```bash
# 1. Dry-run: no key, no network.
python3 app.py --dry-run

# 2. Live: requires NUMINOS_API_KEY (nmk_...) and spends API calls.
NUMINOS_API_KEY=nmk_your_key python3 app.py
```

## What it shows

- Installing and using the SDK: `pip install numinos` — one runtime dependency (httpx).
- Fetching `full-profile` for two people in compact mode (40–52% fewer tokens).
- A client-side pairing heuristic on the returned life-path numbers, the pattern relationship apps use before surfacing deeper tradition data.

## Dedicated compatibility endpoint

For production, prefer the MCP tool `calculate_compatibility` (two full profiles in; resonance score, element balance, life-path pairing, archetype match, timing alignment out) — see [docs/mcp.md](../../docs/mcp.md). The platform's own checker is at https://www.numinosnumerology.com/compatibility.
