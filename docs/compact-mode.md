# Compact mode

Compact mode shortens the field names in a response, for feeding results to an LLM. The numbers are the same.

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

- **AI agent pipelines** — results go back into an LLM context window, where shorter names leave more room.
- **High-volume batch jobs** — responses are smaller.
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

## How much it saves

It depends on how much of a response is field names. Measured on the example above (minified JSON, `o200k_base` tokenizer):

| | Full | Compact | Saved |
|---|---:|---:|---:|
| Characters | 138 | 120 | 13% |
| Tokens | 46 | 44 | 4% |

Short answers save little, because common words such as `reduced` are already one token. Large answers such as `full-profile` have more names to shorten, but no measurement of them is published yet. To measure every endpoint with your own key and tokenizer, run `python3 benchmarks/measure_compact.py`.

The full key map is implemented identically in the API and documented in the OpenAPI spec at https://www.numinosnumerology.com/.well-known/openapi.json.
