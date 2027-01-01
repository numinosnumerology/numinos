# Compact Mode — 40-52% Token Reduction

Compact mode is NUMINOS's token-optimization for LLM workloads. It shortens field names and strips redundant data, cutting the token cost of any response by 40–52% without losing information density.

## Usage

Add `"compact": true` to any request body:

```json
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10", "compact": true}
```

Works on all 17 REST endpoints and through MCP tool calls.

## What changes

Long, self-describing keys map to short ones:

| Full key | Compact key |
|---|---|
| `lifePath` | `lp` |
| `destiny` | `dy` |
| `soulUrge` | `su` |
| `personality` | `ps` |
| `reduced` | `r` |
| `master` | `m` |
| `breakdown` | `bk` |
| `total` | `t` |
| `pinnacles` | `pn` |
| `challenges` | `ch` |
| `nakshatra` | `nak` |
| `ephemeris` | `eph` |
| `panchanga` | `pan` |
| ... | ... |

Nested objects are mapped recursively; unknown keys pass through unchanged, so nothing is dropped.

## When to use it

- **AI agent pipelines** — every response feeds back into an LLM context window; halving tokens doubles effective context.
- **High-volume batch jobs** — bandwidth and parsing overhead both shrink.
- **Not for humans** — dashboards and debuggers should use full mode for readability.

## Example

Full mode (Life Path):

```json
{"endpoint": "life-path", "input": {"birthDate": "1990-05-15"}, "result": {"reduced": 3, "master": false, "breakdown": {"year": 1, "month": 5, "day": 6}}}
```

Compact mode:

```json
{"endpoint": "life-path", "input": {"birthDate": "1990-05-15"}, "result": {"r": 3, "m": false, "bk": {"year": 1, "month": 5, "day": 6}}}
```

Same data, fewer tokens. The full key map is implemented identically in the API and documented in the OpenAPI spec at https://www.numinosnumerology.com/.well-known/openapi.json.
